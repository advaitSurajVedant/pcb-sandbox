"""fr-keepout: Freerouting that sees netless copper (DSN keepouts) + a legalize pass.

CLI: python -m router.fr_keepout <input.kicad_pcb> <output.kicad_pcb> <budget_s> <seed>
Same budget split and one Freerouting thread as eval.baselines.freerouting (its plan()); the DSN export, SES
import and refill go through eval.kicad_py. The legalize pass uses the time left after import (DRC runs are
short; if less than LEGALIZE_MIN_S remain it is skipped and the fact is reported). Prints one JSON line.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

from eval import kicad_py, sexpr
from eval.baselines import freerouting as base
from router.fr_keepout import ceil_split, e143_settings, e105, shares, rules as board_rules, snaps, bundle_step, powerfirst, ribbon, detour, bundle_ripup, fallback, keepout, legalize, pour, regions, repair, reroute, stitch, stub, widthfirst

LEGALIZE_MIN_S = 20.0
STUB_MIN_S = 15.0     # v15: starved-pad stubs need this much time left (each trial = refill + DRC)
STUB_MARGIN_S = 8.0
FALLBACK_MARGIN_S = 25.0  # v18: the grid A* pass ends 25 s before the budget (v17: 27); bms-c1 total must stay <= 275 s
# v5 lever (pcb-260): Freerouting fanout stage off (it took 100-210 s of the ~205 s job on coldfire/video).
# `--fanout` on the command line restores v4 behaviour.
NO_FANOUT = os.environ.get("PCB_E579_FANOUT") != "1"   # E579: v75 sets PCB_E579_FANOUT=1 (fanout on); every other version runs as before
# v9 lever (pcb-bcv): second Freerouting pass on the cleaned board. `--no-reroute` gives v8 behaviour.
REROUTE = True
# v12: the reroute pass gets this much less than the remaining budget (video ended at 280 s of 300 in v11).
REROUTE_MARGIN_S = 20.0
REROUTE_NOSPOT_MIN_S = 90.0  # v18: with no starved spots the pass needs this much time to be worth its fixed ~20 s
FALLBACK = True  # v17 (pcb-bi3): grid A* for connections still unconnected at the end; `--no-fallback` = v16
MASK_CLEARANCE = False  # v22: `--mask-clearance` raises DSN clearances to mask margin + 0.01 mm on strict boards only
STAGED = False  # pcb-foii: `--fr-staged` routes the nets of predicted bundles alone first (a third of the time), fixed for the rest
REGIONS = False  # pcb-nq02: `--fr-regions` routes 4 regions in parallel Freerouting processes first (boards over 250 pads only)
BUNDLE_FIRST = False  # pcb-foii: `--fr-bundle-first` puts the nets of predicted bundles first in the DSN
GRID_RIPUP = False  # pcb-e8ir: `--grid-ripup` runs v28's grid rip-up (ripup.ripup) before the --fr-ripup stage
GRID_RIPUP_S = 120.0  # at most this long for the grid rip-up
RIPUP_RESERVE_S = 0.0  # `--ripup-reserve S`: Freerouting's first job ends S seconds earlier, S is kept for the rip-up stages
STITCH = True  # v16 (pcb-kpn): same-net zone fills joined by through vias; `--no-stitch` = v15


DANGLING_KEEP = False  # pcb-7ji9 (v42): `--dangling-keep-connected` undoes a stub-deletion round that raises the open count
LANE_KEEP_CONNECTED = False  # E293 `--lane-keep-connected`: stub clean-up cuts lane copper at its last joint
DANGLING_TRIM = False  # pcb-fvf0 (v45): `--dangling-trim-overhang` shortens a still-dangling track to its nearest interior contact (trim.py)
DANGLING_CLEAN = False  # pcb-bcw0 step 6: `--dangling-clean` deletes the routed stubs the scorer's DRC names (dangling.py)
DANGLING_RESERVE_S = 40.0  # kept from the pipeline for the stub cleaner when it runs without the finisher
FINISH_S = 0.0  # pcb-bcw0 (v37): `--finisher S` keeps S seconds after v34's pipeline for finisher.finish_inplace


LEARNED_VIAS = False  # E084: `--learned-vias`
PROGRESS_WINDOW = False  # E102 (v50): `--progress-window` (with --time-shares): every repair loop stops after max(60 s, 2 %) without a connection
TIME_SHARES = False  # E099 (v49): `--time-shares` makes the fixed limits shares of the budget (shares.py)


_E190_RESERVE_S = 0.0


class MarginRestart(BaseException):
    """E524: raised from _route when the plain pass's legalize deleted >= PCB_MARGIN_TRIGGER wires (BaseException: no broad `except Exception` swallows it)."""


_TRIG: dict = {}   # E524: per-board record, filled in _route after legalize, attached to the result by route()


def margin_trigger_fires(deleted: int, restarted: bool, env=None) -> bool:
    """E524: True when PCB_MARGIN_TRIGGER=<T> is set, this is the plain pass, and legalize deleted >= T wires."""
    v = (os.environ if env is None else env).get("PCB_MARGIN_TRIGGER", "")
    return bool(v) and not restarted and int(deleted) >= int(float(v))


def route(inp, out, budget_s: float, seed: int = 0) -> dict:
    """E524 wrapper (flag PCB_MARGIN_TRIGGER=<T>, default off = _route_plain unchanged): plain pass; if its legalize deletes
    >= T wires, abandon it and restart the whole board with margin 0.005 mm + pad rings (E506 arm B) in the budget left."""
    if not os.environ.get("PCB_MARGIN_TRIGGER"):
        return _route_plain(inp, out, budget_s, seed)
    t0 = time.monotonic()
    _TRIG.clear()
    try:
        info = _route_plain(inp, out, budget_s, seed)
        info["margin_trigger"] = {**_TRIG, "fired": False}
        return info
    except MarginRestart:
        rec = {**_TRIG, "fired": True, "elapsed_at_trigger": round(time.monotonic() - t0, 1)}
    left = budget_s - (time.monotonic() - t0)
    rec["remaining_s"] = round(left, 1)
    print("e524: legalize deleted %s >= %s at %.0f s; restart with margin+rings, %.0f s left" % (rec.get("deletions"), os.environ["PCB_MARGIN_TRIGGER"], rec["elapsed_at_trigger"], left), file=sys.stderr, flush=True)
    legalize.LOCKED.clear()
    legalize.LOCKED_VIAS.clear()
    for k in ("PCB_E508", "PCB_E513"):   # arm B is explicit; the scoped check must not add rings a second time
        os.environ.pop(k, None)
    os.environ["PCB_E506_MARGIN"] = "0.005"
    os.environ["PCB_E506_PAD"] = "1"
    os.environ["PCB_MARGIN_RESTARTED"] = "1"
    info = _route_plain(inp, out, left, seed)
    rec["restart_finished_in_budget"] = (time.monotonic() - t0) <= budget_s + 5.0
    rec["total_s"] = round(time.monotonic() - t0, 1)
    info["margin_trigger"] = rec
    return info


def _route_plain(inp, out, budget_s: float, seed: int = 0) -> dict:
    """v40's route; with --bundle-finish (E066) the bundle finisher acts last on a board that still has opens."""
    if TIME_SHARES:
        print('time shares: %s' % (shares.apply_window(budget_s) if PROGRESS_WINDOW else shares.apply(budget_s)), file=sys.stderr, flush=True)
    t0 = time.monotonic()
    fin_s = 0.0   # E538: static finisher share, carved off the whole budget up front (Freerouting's job_timeout and the last pass see budget - fin_s)
    if os.environ.get("PCB_FIN_STATIC") == "1" and os.environ.get("PCB_OWN_FINISHER") == "1":
        fin_s = min(_FIN_STATIC_CAP_S, max(_FIN_STATIC_MIN_S, _FIN_STATIC_SHARE * budget_s))
        budget_s = budget_s - fin_s
        print("e538: finisher share %.0f s, router budget %.0f s" % (fin_s, budget_s), file=sys.stderr, flush=True)
    global _E190_RESERVE_S
    _E190_RESERVE_S = min(600.0, 0.06 * budget_s) if os.environ.get("PCB_E190") == "1" else 0.0   # E190: the power pour (the stage that runs to the deadline) ends this much early; the last pass gets it
    if ceil_split.enabled(budget_s):   # E536: the freed Freerouting + reroute seconds join e190's reserve (pour keeps its slot, it starts earlier)
        _E190_RESERVE_S = ceil_split.e190_reserve_s(budget_s, base.plan(budget_s, 0.0)[1])
        print("e536: ceil split on, e190 reserve %.0f s" % _E190_RESERVE_S, file=sys.stderr, flush=True)
    if _E190_RESERVE_S:
        print("e190: pour ends %.0f s before the budget, for the last pass" % _E190_RESERVE_S, file=sys.stderr, flush=True)
    if os.environ.get("PCB_E161") == "1" or os.environ.get("PCB_WITH_RULES") == "1":   # E180: PCB_WITH_RULES only copies the rules (no plan path). E176: a board with no project file beside it gets the Referee's rules for both routes
        from . import e161
        inp = e161.with_rules(inp, out)
    if os.environ.get("PCB_E181_PLAN_ONLY") == "1":   # E181 (default off): no v40 first; the via-free plan route gets the whole budget_s
        return _e161_plan(inp, out, budget_s, seed)
    plan_info = None
    e155 = os.environ.get("PCB_E155") == "1"   # E155 (default off): the plan route for boards with area per connection <= 16 mm2, v40 for the rest
    e155_plan = False
    if e155:
        from . import e155_pick
        try:
            apc = e155_pick.area_per_conn(inp)
            e155_plan = apc <= e155_pick.THRESHOLD
        except Exception as e:  # noqa: BLE001
            apc = -1.0
            print("e155: pick failed, v40: %s" % e, file=sys.stderr, flush=True)
        print("e155: area_per_conn %.1f -> %s" % (apc, "plan" if e155_plan else "v40"), file=sys.stderr, flush=True)
    if e155_plan:
        os.environ["PCB_PLAN_MARGIN_MM"] = "0"
        os.environ["PCB_E138_ARM"] = "A"
        os.environ["PCB_E140_ARM"] = "K15"
    if os.environ.get("PCB_E136") == "1" or e155_plan:   # E136: via-free first pass + grouped layer change, laid before Freerouting
        tp = time.monotonic()
        orig_inp = inp
        inp, plan_info = _e136_plan(inp, out, budget_s)
        arm = os.environ.get("PCB_E138_ARM", "")   # E138 (default off): A = Freerouting keeps v40's full clock on top of the plan's time; B = A + DRC-bad plan copper removed
        take = os.environ.get("PCB_E140_ARM", "")   # E140 (default off): T/U = take back planned nets crossing a left connection (U: + their bundle), then arm A's clock
        if (take in ("T", "U", "N", "L") or take[:1] in ("K", "M")) and plan_info and "error" not in plan_info:
            plan_info["e140"] = _e140_take(inp, take, orig_inp)
            arm = arm or "A"
        if arm in ("A", "B"):
            if arm == "B" and plan_info and "error" not in plan_info:
                plan_info["e138_removed"] = _e138_strip(inp)
            budget_s = budget_s + (time.monotonic() - tp)
            print("e138: arm %s, budget now %.0f s" % (arm, budget_s), file=sys.stderr, flush=True)
    e233 = os.environ.get("PCB_E233") == "1"   # E233 (default off): v40 gets (1 - share) of the budget, the via-spot stage the rest
    share = float(os.environ.get("PCB_E233_SHARE", "0.4")) if e233 else 0.0
    info = _route_v40(inp, out, budget_s * (1 - share), seed)
    if e233 and Path(out).exists():
        try:
            from router.learn.viaspot import stage as e233_stage
            info["e233"] = e233_stage.via_stage(lambda i, o, b, sd: _route_v40(i, o, b, sd), out, inp, t0 + budget_s - 3.0, seed)
        except Exception as e:  # optional stage: never lose the routed board to it
            info["e233"] = {"error": f"{type(e).__name__}: {str(e)[:150]}"}
        snaps.snap(out, "via_spot")
    if e155:
        info["e155"] = {"plan": e155_plan}
    if plan_info:
        info["e136"] = plan_info
    if os.environ.get("PCB_E161") == "1":   # E161 (default off): after v40, the plan path in the added time, the better board kept
        from . import e161
        info["e161"] = e161.hybrid(inp, out, budget_s, seed, t0, info, _e161_plan)
    if bundle_step.ENABLED:
        info["bundle_finish"] = bundle_step.finish_after(out, inp, t0, budget_s)
    _after = os.environ.get("PCB_FINISHER_ORDER") == "after" and not fin_s   # E501: finisher runs after the last pass (as pre-checked), on a slice taken off the end of the last pass
    if os.environ.get("PCB_OWN_FINISHER") == "1" and Path(out).exists() and not _after and not fin_s:   # E252 (default off): last stage, round 1 of our two-layer search on the opens left; a wire stays only if batch DRC shows 0 new shorts and 0 new errors; clean boards untouched
        info["own_finisher"] = _own_finish(out, inp, budget_s)
        snaps.snap(out, "own_finisher")
    if os.environ.get("PCB_E190") == "1" and Path(out).exists():   # E190 (default off): last stage, free-path connections added back one at a time; kept only if shorts and errors do not rise and opens fall
        try:
            from . import last_pass
            info["e190"] = last_pass.last_pass(out, inp, t0 + budget_s - 3.0 - (_FIN_SLICE * budget_s if _after else 0.0), extra_args=["grid-rules", "grid-net-width", "grid-legal"])
        except Exception as e:  # optional pass: never lose the routed board to it
            info["e190"] = {"error": f"{type(e).__name__}: {str(e)[:150]}"}
        snaps.snap(out, "last_pass")
    if os.environ.get("PCB_OWN_FINISHER") == "1" and fin_s and Path(out).exists():   # E538: own time, the router above already ended fin_s early
        info["own_finisher"] = _own_finish(out, inp, budget_s, cap_s=fin_s)
        snaps.snap(out, "own_finisher")
    if os.environ.get("PCB_OWN_FINISHER") == "1" and _after and not fin_s and Path(out).exists():   # E501: the slice is 12% of the budget (the finisher used at most 66 s of 608 in s2)
        info["own_finisher"] = _own_finish(out, inp, budget_s, cap_s=_FIN_SLICE * budget_s)
        snaps.snap(out, "own_finisher")
    return info


_FIN_SLICE = 0.12
_FIN_STATIC_SHARE, _FIN_STATIC_CAP_S, _FIN_STATIC_MIN_S = 0.02, 120.0, 20.0   # E538: replay used 42-44 s on Aleste (budget ~3700-4400 s)


def _own_finish(out, inp, budget_s: float, cap_s: float | None = None) -> dict:
    """E252: the own-search finisher on a board that still has opens; extra time = PCB_OWN_FINISHER_SHARE (default 0.5) of the board's budget."""
    try:
        from router.finish import own_finisher as of
        opens = of._opens(out, inp)
        if not opens:
            return {"skipped": "no opens"}
        work = Path(out).resolve().parent / "own-finisher"
        work.mkdir(parents=True, exist_ok=True)
        res = of.finish(out, inp, work, rounds=1, budget_s=cap_s if cap_s is not None else budget_s * float(os.environ.get("PCB_OWN_FINISHER_SHARE", "0.5")), opens=opens,
                     r4=os.environ.get("PCB_FINISHER_R4", "0") == "1")
        fin = Path(res.get("final", ""))
        if res.get("new_shorts", 1) == 0 and res.get("new_drc", 1) == 0 and fin.is_file() and fin.resolve() != Path(out).resolve() \
                and res.get("opens_after", 1 << 30) < res.get("opens_before", 0):
            shutil.copyfile(fin, out)
            res["applied"] = True
        res.setdefault("applied", False)
        print("own_finisher: " + json.dumps(res), file=sys.stderr, flush=True)
        return res
    except Exception as e:  # optional stage: never lose the routed board to it
        return {"error": f"{type(e).__name__}: {str(e)[:150]}"}


def _e161_plan(inp, pout, left_s: float, seed: int) -> dict:
    """E161: the E155 plan path (plan + K15 take-back, then v40's Freerouting pipeline) with left_s in all, written to pout."""
    keep = {k: os.environ.get(k) for k in ("PCB_PLAN_MARGIN_MM", "PCB_E138_ARM", "PCB_E140_ARM")}
    os.environ.update(PCB_PLAN_MARGIN_MM="0", PCB_E138_ARM="A", PCB_E140_ARM="K15")
    try:
        t1 = time.monotonic()
        pinp, plan_info = _e136_plan(inp, pout, left_s)
        if plan_info and "error" not in plan_info:
            plan_info["e140"] = _e140_take(pinp, "K15", inp)
        info = _route_v40(pinp, pout, left_s - (time.monotonic() - t1), seed)
        info["e136"] = plan_info
        return info
    finally:
        for k, v in keep.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def _e136_plan(inp, out, budget_s: float):
    """PCB_E136: plan stage in KiCad's python (pcbnew); returns (planned board path, its stats). It runs to the end of pass 2 (900 s cap,
    then v40 gets the full budget); on any failure the original input is routed unchanged."""
    work = Path(out).resolve().parent / "e136-work"
    work.mkdir(parents=True, exist_ok=True)
    dst = work / "plan.kicad_pcb"
    shutil.copyfile(inp, dst)
    for ext in (".kicad_pro", ".kicad_dru"):
        if Path(inp).with_suffix(ext).exists():
            shutil.copyfile(Path(inp).with_suffix(ext), dst.with_suffix(ext))
    root = Path(__file__).resolve().parents[2]
    req = None
    for suite in ("dev-v2-rs", "place-v2-rs"):
        q = root / "eval/suites/rs" / suite / Path(inp).resolve().parent.name / "input.required.json"
        if q.exists():
            req = q
            break
    r = subprocess.run(["/usr/bin/python3", "-m", "router.fr_keepout.e136", str(inp), str(dst), str(req) if req else "-",
                        str(min(900.0, budget_s))], cwd=root, capture_output=True, text=True)
    try:
        st = json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:  # noqa: BLE001
        print("e136: plan failed " + (r.stderr or "")[-300:], file=sys.stderr, flush=True)
        return inp, {"error": "plan failed"}
    print("e136: " + json.dumps(st), file=sys.stderr, flush=True)
    return str(dst), st


def _e140_take(plan, arm, src) -> dict:
    """E140: take planned nets back (router/fr_keepout/e140_take.py, KiCad's python); the input board is the original of the plan."""
    root = Path(__file__).resolve().parents[2]
    r = subprocess.run(["/usr/bin/python3", "-c", "import sys,json,os;from router.fr_keepout.e140_take import take;"
                        "r=take(sys.argv[1],sys.argv[2],sys.argv[3]);sys.stdout.write('\\n'+json.dumps(r)+'\\n');sys.stdout.flush();os._exit(0)",
                        str(plan), arm, str(src)], cwd=root, capture_output=True, text=True)
    try:
        st = json.loads([ln for ln in r.stdout.splitlines() if ln.startswith("{")][-1])
        st.pop("nets", None)
        print("e140: " + json.dumps(st), file=sys.stderr, flush=True)
        return st
    except Exception:  # noqa: BLE001
        return {"error": (r.stderr or "")[-200:]}


def _e138_strip(plan) -> dict:
    """E138 arm B: delete every plan track or via that sits in a DRC error the plan board has and the input has not (KiCad's python)."""
    root = Path(__file__).resolve().parents[2]
    r = subprocess.run(["/usr/bin/python3", "-m", "router.fr_keepout.e138_strip", str(plan)], cwd=root, capture_output=True, text=True)
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:  # noqa: BLE001
        return {"error": (r.stderr or "")[-200:]}


def _route_v40(inp, out, budget_s: float, seed: int = 0) -> dict:
    """v40's route; with --detour-pour (pcb-r0xj, v47) corridors are reserved before and zoned after it."""
    if detour.RETRY:
        return _route_detour_retry(inp, out, budget_s, seed)
    if not detour.ENABLED:
        return _route_all(inp, out, budget_s, seed)
    t0 = time.monotonic()
    work = Path(out).resolve().parent / "detour-work"
    inp2, items = detour.make_plan(inp, work)
    if not items:
        print("detour_pour: nets [] added 0", file=sys.stderr, flush=True)
        return _route_all(inp, out, budget_s - (time.monotonic() - t0), seed)
    info = _route_all(inp2, out, budget_s - (time.monotonic() - t0) - detour.RESERVE_S, seed)
    try:
        info["detour"] = detour.finish(out, inp, items, work, t0 + budget_s - 3.0)
    except Exception as e:  # optional pass: never lose the routed board to it
        info["detour"] = {"error": f"{type(e).__name__}: {str(e)[:150]}"}
    print("detour_pour: %s" % json.dumps(info["detour"]), file=sys.stderr, flush=True)
    info["total_s"] = round(time.monotonic() - t0, 2)
    return info


def _route_detour_retry(inp, out, budget_s: float, seed: int = 0) -> dict:
    """pcb-w016 (v48): v40's route unchanged; only if it ends with opens on a net the detour plan names, one
    whole-board retry from the reserved-corridor input in the time left; kept only with fewer opens."""
    t0 = time.monotonic()
    info = _route_all(inp, out, budget_s, seed)

    def log(m):
        print("detour_retry: " + m, file=sys.stderr, flush=True)

    try:
        out = Path(out)
        if not out.exists():
            log("skipped no output")
            return info
        first = pour._score(out, Path(inp))[0]
        if not first:
            log("skipped clean")
            return info
        left = budget_s - (time.monotonic() - t0)
        if left < 150.0:
            log("skipped no time (left %d s)" % left)
            return info
        work = out.resolve().parent / "detour-work"
        inp2, items = detour.make_plan(inp, work)
        names = {it["net"] for it in items}
        if not items or not (names & set(pour.open_nets(first))):
            log("skipped no planned open net")
            return info
        o2 = work / "retry" / out.name
        o2.parent.mkdir(parents=True, exist_ok=True)
        end = t0 + budget_s - 30.0
        left = end - time.monotonic()
        _route_all(inp2, o2, left - detour.RESERVE_S, seed)
        detour.finish(o2, inp, items, work, end)
        second = pour._score(o2, Path(inp))
        if len(second[0]) < len(first):
            out.write_text(o2.read_text())
            log("kept retry opens %d -> %d" % (len(first), len(second[0])))
            info["detour_retry"] = [len(first), len(second[0])]
        else:
            log("kept first opens %d, retry %d" % (len(first), len(second[0])))
    except Exception as e:  # optional pass: never lose the first route
        log("error %s: %s" % (type(e).__name__, str(e)[:120]))
    info["total_s"] = round(time.monotonic() - t0, 2)
    return info


def _route_all(inp, out, budget_s: float, seed: int = 0) -> dict:
    """v34's pipeline in budget_s - FINISH_S, then (opt-in) our own finishing step in the reserve."""
    t0 = time.monotonic()
    if pour.ENABLED:  # pcb-s3wl (v38): opt-in power pour after the stub cleanup, in its own reserve
        info = _route_main(inp, out, budget_s - pour.RESERVE_S, seed, t0)
        _via2(info, inp, out, t0, budget_s - pour.RESERVE_S, seed)
        return _pour(info, inp, out, t0, budget_s)
    info = _route_main(inp, out, budget_s, seed, t0)
    dur1 = time.monotonic() - t0
    _via2(info, inp, out, t0, budget_s, seed)
    if RETRY_LEFT:  # pcb-n5fn (v40): whole-route retries in the time left while attempt 1 ends with opens/shorts
        _retry(info, inp, out, t0, budget_s, seed, dur1)
        snaps.snap(out, "retry")
    if POUR_AFTER:  # pcb-axzf (v39): v37's pipeline with its full budget, the pour only in the time left
        left = budget_s - (time.monotonic() - t0)
        if left < pour.MIN_S + 10.0:
            print("power-pour skipped: %.0f s left" % left, file=sys.stderr, flush=True)
            info["pour"] = {"skipped": "time", "left_s": round(left, 1)}
            return info
        return _pour(info, inp, out, t0, budget_s)
    return info


RETRY_LEFT = False  # pcb-n5fn (v40): `--retry-left` = rerun the whole route in the time left while it ends with opens
RETRY_FACTOR = 1.5
RETRY_SLACK_S = 20.0


def _better(a, b) -> bool:
    """Score a = (shorts, opens, errors) is lexicographically better than b."""
    return tuple(a) < tuple(b)


def _retry(info: dict, inp, out, t0: float, budget_s: float, seed: int, dur1: float) -> None:
    """Attempt 1 is in `out`. While its score has shorts or opens and the time left is at least RETRY_FACTOR x the
    attempt's duration + RETRY_SLACK_S (and leaves the pour its minimum + reserve when --power-pour-after is on),
    route again from scratch into a temp folder; keep that result only if its score is strictly better."""
    log: list = []
    info["retry"] = log
    out = Path(out)
    try:
        if not out.exists():
            return
        work = out.resolve().parent / "fr-work"
        best = reroute._score(out, work / "input.kicad_pcb", work)
        k = 0
        dur = dur1
        reserve = (pour.MIN_S + 10.0 + pour.RESERVE_S) if POUR_AFTER else 5.0
        while best[0] > 0 or best[1] > 0:
            left = budget_s - (time.monotonic() - t0) - reserve
            need = RETRY_FACTOR * dur + RETRY_SLACK_S
            if left < need:
                log.append({"k": k + 1, "skipped": "time", "left_s": round(left, 1), "need_s": round(need, 1)})
                break
            k += 1
            t1 = time.monotonic()
            d = out.resolve().parent / f"retry{k}"
            if d.exists():
                shutil.rmtree(d)
            d.mkdir(parents=True)
            o2 = d / out.name
            rec: dict = {"k": k}
            try:
                _route_main(inp, o2, left, seed, t1)
            except SystemExit:
                rec["note"] = "no session"
            rec["kept"] = False
            if o2.exists():
                sc = reroute._score(o2, d / "fr-work" / "input.kicad_pcb", d / "fr-work")
                rec["score"] = list(sc)
                if _better(sc, best):
                    out.write_text(o2.read_text())
                    best = sc
                    rec["kept"] = True
            dur = time.monotonic() - t1
            rec["s"] = round(dur, 1)
            log.append(rec)
            print("retry %d: score %s, %.0f s, kept %s" % (k, rec.get("score"), dur, "yes" if rec["kept"] else "no"),
                  file=sys.stderr, flush=True)
            shutil.rmtree(d, ignore_errors=True)
        info["retry_final"] = list(best)
    except Exception as e:  # optional pass: never lose the routed board to it
        log.append({"error": f"{type(e).__name__}: {str(e)[:150]}"})
    info["total_s"] = round(time.monotonic() - t0, 2)


POUR_AFTER = False  # pcb-axzf (v39): `--power-pour-after` = v37's full pipeline, then the pour in the time left
VIA2_COST = 0  # pcb-cjgt (tidy-small-v1): `--via-price-second N` = a second full pass with Freerouting's via cost N, small boards only
VIA2_MAX_PADS = 120
DIR2_ARGS: list = []  # pcb-48oi: `--dir-prices-second k=v,k=v` = extra Freerouting scoring options (direction/bend prices) in the via second pass only
OPT2_THR = None  # pcb-n9um (tidy-small-r1): `--opt-threshold-second X` = Freerouting optimizer improvement threshold X in the second pass; kept if fewer bends and no more vias
VIA2_MIN_S = 150.0  # the second pass needs at least this much of the budget left, else it is skipped


def _count_vias(path) -> int:
    return len(re.findall(r"\(via\b", Path(path).read_text(errors="replace")))


def _bends(path) -> float:
    from eval import structure
    from router.tidy.metrics import metrics as tm
    return tm(structure.read_board(path), 0.2)["m3_bends_per_10mm"]


def _via2_ok(sc) -> bool:
    """First pass qualifies: no open connection, no short (first two numbers 0), whatever the error count (the
    designers' own rule errors are in it; the scorer does not count them)."""
    return len(sc) >= 2 and sc[0] == 0 and sc[1] == 0


def _via2_keep(base, sc2) -> bool:
    """Second pass is kept only if its first two numbers are 0 and its errors are at most the first pass's."""
    return _via2_ok(sc2) and sc2[2] <= base[2]


def _via2(info: dict, inp, out, t0: float, budget_s: float, seed: int) -> None:
    """Small boards v37 already ends clean (the router's own DRC score (0,0,0)): rerun with a via price, keep the
    new route only if it is also clean and has fewer vias. Any other board: one 'skipped' line, nothing else."""
    if not VIA2_COST:
        return
    v: dict = {}
    info["via2"] = v
    try:
        out = Path(out)
        pads = regions.pad_dump(inp)["pads"]
        v["pads"] = pads
        rules = out.resolve().parent / "fr-work" / "input.kicad_pcb"
        if pads > VIA2_MAX_PADS:
            v["skipped"] = "pads>%d" % VIA2_MAX_PADS
        elif not out.exists():
            v["skipped"] = "no route"
        else:
            work = out.resolve().parent / "fr-work"
            base_sc = reroute._score(out, rules, work)
            v["first"] = list(base_sc)
            left = budget_s - (time.monotonic() - t0) - 5.0
            if not _via2_ok(base_sc):
                v["skipped"] = "first pass not clean"
            elif left < VIA2_MIN_S:
                v["skipped"] = "time"
            else:
                t1 = time.monotonic()
                v2 = out.resolve().parent / "via2"
                v2.mkdir(exist_ok=True)
                o2 = v2 / out.name
                reroute.EXTRA_FR_ARGS.append(f"--router.scoring.via_costs={int(VIA2_COST)}")
                for kv in DIR2_ARGS:
                    reroute.EXTRA_FR_ARGS.append(f"--router.scoring.{kv}")
                if OPT2_THR is not None:
                    reroute.EXTRA_FR_ARGS.append(f"--router.optimizer.improvement_threshold={OPT2_THR}")
                try:
                    _route_main(inp, o2, left, seed, t1)
                except SystemExit:
                    v["skipped"] = "second pass wrote no session"
                if o2.exists():
                    sc2 = reroute._score(o2, v2 / "fr-work" / "input.kicad_pcb", v2 / "fr-work")
                    n1, n2 = _count_vias(out), _count_vias(o2)
                    v.update(second=list(sc2), vias_first=n1, vias_second=n2)
                    if OPT2_THR is not None or DIR2_ARGS:
                        keep = _via2_keep(base_sc, sc2) and n2 <= n1 and _bends(o2) < _bends(out)
                        v["bends"] = [_bends(out), _bends(o2)]
                    else:
                        keep = _via2_keep(base_sc, sc2) and n2 < n1
                    if keep:
                        out.write_text(o2.read_text())
                        v["kept"] = "second"
                    else:
                        v["kept"] = "first"
                v["s"] = round(time.monotonic() - t1, 1)
    except Exception as e:  # optional pass: never lose the routed board to it
        v["error"] = f"{type(e).__name__}: {str(e)[:150]}"
    print("via-price-second: %s" % json.dumps(v), file=sys.stderr, flush=True)
    info["total_s"] = round(time.monotonic() - t0, 2)


def _pour(info: dict, inp, out, t0: float, budget_s: float) -> dict:
    if Path(out).exists():
        try:
            rules = Path(out).resolve().parent / "fr-work" / "input.kicad_pcb"
            info["pour"] = pour.power_pour(out, rules if rules.exists() else inp, t0 + budget_s - 3.0 - _E190_RESERVE_S)
            print("power-pour: %s" % json.dumps(info["pour"]), file=sys.stderr, flush=True)
        except Exception as e:  # optional pass: never lose the routed board to it
            info["pour"] = {"error": f"{type(e).__name__}: {str(e)[:150]}"}
        snaps.snap(out, "pour")
    info["total_s"] = round(time.monotonic() - t0, 2)
    return info


def _fb_deadline(t0: float, budget_s: float) -> float:
    """The grid fallback's end. With --learned-vias (E084) the fallback gets the first half of the window v40 leaves
    and the via finisher the second half (the evidence: the finisher closed 170 via opens in a v40-sized window)."""
    end = t0 + budget_s - FALLBACK_MARGIN_S
    if ceil_split.enabled(budget_s):   # E536: capped at fallback's v70 seconds so it cannot take the freed time
        end = min(end, time.monotonic() + ceil_split.fallback_cap_s(budget_s))
    return end - 0.5 * (end - time.monotonic()) if LEARNED_VIAS else end


def _route_main(inp, out, budget_s: float, seed: int, t0: float) -> dict:
    if FINISH_S <= 0 or budget_s <= FINISH_S + 60:
        info = _route(inp, out, budget_s - (DANGLING_RESERVE_S if DANGLING_CLEAN else 0.0), seed)
        return _post_retry(_dangling(info, inp, out, t0, budget_s), out, t0, budget_s) if DANGLING_CLEAN else info
    info = _route(inp, out, budget_s - FINISH_S, seed)
    left = budget_s - (time.monotonic() - t0) - 5.0
    try:
        from router.fr_keepout import finisher
        if left >= 30 and Path(out).exists():
            info["finisher"] = finisher.finish_inplace(Path(out), left)
            print(info["finisher"]["line"], file=sys.stderr, flush=True)
    except Exception as e:  # optional pass: never lose the routed board to it
        info["finisher"] = {"error": f"{type(e).__name__}: {str(e)[:150]}"}
    info["total_s"] = round(time.monotonic() - t0, 2)
    return _post_retry(_dangling(info, inp, out, t0, budget_s), out, t0, budget_s) if DANGLING_CLEAN else info


POST_RETRIES = 0  # pcb-oz62 (v43): `--post-retries K` re-runs fallback + dangling clean-up up to K times while the board is unclean
POST_GUARD = 1.5  # a try starts only if the time left >= POST_GUARD x the first try's seconds + POST_SLACK_S
POST_SLACK_S = 60.0


def _gained(i: dict) -> int:
    f = i.get("fallback") or {}
    return int(f.get("added") or 0) + int((i.get("grid_ripup") or {}).get("kept") or 0) + int((i.get("fr_ripup") or {}).get("kept") or 0)


def _again(info: dict, inp, out, work, t0: float, budget_s: float) -> list:
    """E102: while the last fallback/rip-up pass connected something and time is left, run both again."""
    log, prev = [], _gained(info)
    end = t0 + budget_s - FALLBACK_MARGIN_S
    rules = work / "input.kicad_pcb"
    while prev > 0 and end - time.monotonic() >= fallback.MIN_S + 10.0:
        rec: dict = {"round": len(log) + 1}
        log.append(rec)
        t1 = time.monotonic()
        try:
            if FALLBACK:
                fb = fallback.fallback(out, rules, end)
                rec["fallback_added"] = int(fb.get("added") or 0)
            if (repair.FR_RIPUP or GRID_RIPUP) and end - time.monotonic() >= 40.0:
                from eval import metrics as _m
                from router.fr_keepout import ripup as _rip

                def _key(p):
                    if repair.FR_RIPUP_DRC:
                        return reroute._score(p, rules, work)
                    t = _m.tiers(inp, p)
                    rj = t["detail"].get("required_joins") or {}
                    return (t["T1_shorts"] or 0, (rj.get("suite_nets") or 0) - (rj.get("made") or 0), t["T3_drc_errors"] or 0)
                if GRID_RIPUP:
                    rec["grid_kept"] = _rip.ripup(out, rules, work, end, _key)["kept"]
                if repair.FR_RIPUP:
                    rec["fr_kept"] = _rip.ripup_fr(out, rules, work, end, _key, NO_FANOUT)["kept"]
        except Exception as e:  # noqa: BLE001  optional pass
            rec["error"] = f"{type(e).__name__}: {str(e)[:120]}"
            break
        rec["s"] = round(time.monotonic() - t1, 1)
        prev = rec.get("fallback_added", 0) + rec.get("grid_kept", 0) + rec.get("fr_kept", 0)
        rec["gained"] = prev
    snaps.snap(out, "again")
    return log


def _post_retry(info: dict, out, t0: float, budget_s: float) -> dict:
    r = _post_retry0(info, out, t0, budget_s)
    if POST_RETRIES > 0:
        snaps.snap(out, "retry")
    return r


def _post_retry0(info: dict, out, t0: float, budget_s: float) -> dict:
    """After the dangling clean-up: while the board has an open connection or a short, restore the state saved before
    the fallback, shuffle the net order with random.Random(try index), run fallback + dangling clean-up again, keep the
    try with the fewest (shorts, opens, errors) (earlier try wins ties; a try with a short never beats one without)."""
    if POST_RETRIES <= 0:
        return info
    log: list = []
    info["post_retry"] = log
    out = Path(out)
    try:
        from router.fr_keepout import dangling
        work = out.resolve().parent / "fr-work"
        pre, rules = work / "pre_fallback.kicad_pcb", work / "input.kicad_pcb"
        if not out.exists() or not pre.exists():
            log.append({"skipped": "no saved state"})
            return info
        ts = time.monotonic()
        best = reroute._score(out, rules, work)
        score_s = time.monotonic() - ts
        seg = (info.get("fallback_s") or 0.0) + ((info.get("dangling") or {}).get("s") or 0.0) + score_s
        log.append({"try": 1, "s": round(seg, 1), "score": list(best), "kept": True})
        best_bytes = None
        for k in range(2, POST_RETRIES + 2):
            if best[0] == 0 and best[1] == 0:
                break
            left = budget_s - (time.monotonic() - t0)
            need = POST_GUARD * seg + POST_SLACK_S
            if left < need:
                log.append({"try": k, "skipped": "time", "left_s": round(left, 1), "need_s": round(need, 1)})
                break
            if best_bytes is None:
                best_bytes = out.read_bytes()
            t1 = time.monotonic()
            rec: dict = {"try": k}
            fallback.SHUFFLE_SEED = k
            try:
                shutil.copyfile(pre, out)
                fallback.fallback(out, rules, t0 + budget_s - FALLBACK_MARGIN_S)
                dangling.clean(out, rules, rules, t0 + budget_s - 3.0, keep_connected=DANGLING_KEEP or LANE_KEEP_CONNECTED,
                               lane_keys=set(legalize.LOCKED) if LANE_KEEP_CONNECTED else None)
                if DANGLING_TRIM:  # pcb-vmu9 (v46): the same overhang trim as the first try
                    from router.fr_keepout import trim
                    rec["trim"] = tr = trim.trim_overhang(out, rules, rules, t0 + budget_s - 3.0)
                    print("dangling-trim (post-retry %d): found=%d trimmed=%d opens before/after=%s/%s" % (
                        k, tr["found"], tr["trimmed"], tr["opens_before"], tr["opens_after"]),
                        file=sys.stderr, flush=True)
                sc = reroute._score(out, rules, work)
                rec["score"] = list(sc)
                rec["kept"] = _better(sc, best)
                if rec["kept"]:
                    best, best_bytes = sc, out.read_bytes()
            except Exception as e:  # a failed try never loses the routed board
                rec["error"] = f"{type(e).__name__}: {str(e)[:150]}"
                rec["kept"] = False
            finally:
                fallback.SHUFFLE_SEED = None
                out.write_bytes(best_bytes)
            rec["s"] = round(time.monotonic() - t1, 1)
            log.append(rec)
            if shares.WINDOW and not rec["kept"]:
                break
            print("post-retry %d: score %s, %.0f s, kept %s" % (k, rec.get("score"), rec["s"],
                  "yes" if rec["kept"] else "no"), file=sys.stderr, flush=True)
        info["post_retry_final"] = list(best)
    except Exception as e:  # optional pass: never lose the routed board to it
        log.append({"error": f"{type(e).__name__}: {str(e)[:150]}"})
    info["total_s"] = round(time.monotonic() - t0, 2)
    return info


def _dangling(info: dict, inp, out, t0: float, budget_s: float) -> dict:
    if Path(out).exists():
        try:
            from router.fr_keepout import dangling
            rules = Path(out).resolve().parent / "fr-work" / "input.kicad_pcb"
            info["dangling"] = dangling.clean(out, rules if rules.exists() else inp, inp, t0 + budget_s - 3.0,
                                             keep_connected=DANGLING_KEEP or LANE_KEEP_CONNECTED,
                                             lane_keys=set(legalize.LOCKED) if LANE_KEEP_CONNECTED else None)
            d = info["dangling"]
            print("dangling-clean: rounds=%d deleted=%d left=%s" % (d["rounds"], d["deleted"], d["left"]),
                  file=sys.stderr, flush=True)
            if d.get("guard"):
                g = d["guard"]
                print("dangling-guard: rounds=%d deleted=%d undone=%d opens before/after=%s/%s" % (
                    g["rounds"], d["deleted"], g["undone"], g["opens_before"], g["opens_after"]),
                    file=sys.stderr, flush=True)
        except Exception as e:  # optional pass: never lose the routed board to it
            info["dangling"] = {"error": f"{type(e).__name__}: {str(e)[:150]}"}
        if DANGLING_TRIM:
            try:
                from router.fr_keepout import trim
                rules = Path(out).resolve().parent / "fr-work" / "input.kicad_pcb"
                info["trim"] = tr = trim.trim_overhang(out, rules if rules.exists() else inp, inp, t0 + budget_s - 3.0)
                print("dangling-trim: found=%d trimmed=%d opens before/after=%s/%s" % (
                    tr["found"], tr["trimmed"], tr["opens_before"], tr["opens_after"]), file=sys.stderr, flush=True)
            except Exception as e:  # optional pass: never lose the routed board to it
                info["trim"] = {"error": f"{type(e).__name__}: {str(e)[:150]}"}
        snaps.snap(out, "dangling")
    info["total_s"] = round(time.monotonic() - t0, 2)
    return info


def _e142_plan(inp, text: str) -> dict:
    """E142: plan nets by the order test (scripts/e142_plan.py), hand the plan to Freerouting as per-class use_layer."""
    import importlib.util
    from router.fr_keepout import e142_layers
    sd = Path(__file__).resolve().parents[2] / "scripts"
    sys.path.insert(0, str(sd))
    try:
        import e142_plan
        if os.environ.get("PCB_LAYER_PLAN_FILE"):  # E145: a plan made elsewhere (learned one-layer nets)
            plan, rows = json.loads(Path(os.environ["PCB_LAYER_PLAN_FILE"]).read_text()), []
        else:
            plan, rows = e142_plan.plan_nets(inp)
    finally:
        sys.path.remove(str(sd))
    text2, st = e142_layers.apply(text, plan)
    reroute.LAYER_PLAN = dict(plan)  # E362: later passes (p2-*.dsn) get the same hold
    return {"bundles": len(rows), "nets_planned": len(plan), "nets_enforced": st["nets"], "classes_split": st["classes_split"],
            "_text": text2}


def _route(inp, out, budget_s: float, seed: int = 0) -> dict:
    t0 = time.monotonic()
    if snaps._T0 is None:
        snaps.reset()
    inp, out = Path(inp).resolve(), Path(out).resolve()
    work = out.parent / "fr-work"
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    board = work / "board.kicad_pcb"
    shutil.copyfile(inp, board)
    for ext in (".kicad_pro", ".kicad_dru"):
        if inp.with_suffix(ext).exists():
            shutil.copyfile(inp.with_suffix(ext), board.with_suffix(ext))
    info: dict = {"router": "fr-keepout", "threads": base.THREADS, "seed": seed, "seed_inert": True,  # Freerouting 2.4.1 gets no seed (pcb-4ba)
                  "budget_s": budget_s}
    dsn, ses = work / "board.dsn", work / "board.ses"
    kicad_py.run("export-dsn", board, dsn)
    items = keepout.netless_items(sexpr.parse_file(inp))
    minima = keepout.board_minima(inp.with_suffix(".kicad_pro"))
    text, info["permissive_keepouts_removed"] = keepout.strip_permissive_keepouts(
        dsn.read_text(), keepout.permissive_zone_polygons(sexpr.parse_file(inp)))
    text, info["power_layers_to_signal"] = keepout.power_layers_to_signal(text)
    text = keepout.clamp_dsn(keepout.patch_dsn(text, items), minima)
    clr_floor = 0.0
    if MASK_CLEARANCE:
        clr_floor = keepout.mask_clearance_floor(text, keepout.pad_to_mask_mm(inp))
        if os.environ.get("PCB_E464") == "1":  # E464 (default off): floor from the board's own rule when below the mask floor
            clr_floor = keepout.own_rule_floor(text, keepout.pad_to_mask_mm(inp), inp.with_suffix(".kicad_pro"))
        if os.environ.get("E432_FLOOR"):  # E432 measure only: override the floor in mm (0 = net class)
            clr_floor = float(os.environ["E432_FLOOR"])
        info["mask_clearance_floor_mm"] = clr_floor
        if clr_floor:
            text = keepout.clamp_dsn(text, {**minima, "min_clearance": max(minima.get("min_clearance", 0), clr_floor)})
    text, info["edge_keepouts_grown"] = keepout.inflate_edge_keepouts(text, minima.get("min_copper_edge_clearance", 0))
    text, info["board_rules"] = board_rules.apply_board_rules(text, sexpr.parse_file(inp), minima)
    if os.environ.get("PCB_E508") == "1":  # E508 (default off): E506 arm B (rings + 0.005 mm margin) only when the board's own ring check fires
        text, info["e508"] = board_rules.e508_scoped(text, sexpr.parse_file(inp))
    if os.environ.get("PCB_E513") == "1":  # E513 (default off): pad rings only (no margin) where the E508 ring check fires
        text, info["e513"] = board_rules.e508_scoped(text, sexpr.parse_file(inp), margin_mm=0.0)
    if os.environ.get("PCB_E506_PAD") == "1":  # E506 (default off): scoped pad-local clearance rings
        text, info["e506_pad"] = board_rules.scoped_pad_rules(text, sexpr.parse_file(inp))
    if os.environ.get("PCB_E506_MARGIN"):  # E506 (default off): mm added to every DSN clearance
        text = board_rules.margin_dsn(text, float(os.environ["PCB_E506_MARGIN"]))
        info["e506_margin_mm"] = float(os.environ["PCB_E506_MARGIN"])
    if os.environ.get("PCB_E509"):  # E509 (default off): one bundle's nets in their own class (layer-limited or control)
        from router.fr_keepout import e509
        text, info["e509"] = e509.apply(text, os.environ["PCB_E509"], os.environ.get("PCB_E509_MODE", "layer"))
    if os.environ.get("PCB_NECK_WALLED") in ("1", "scoped"):  # E231 (default off): Power-class nets walled in at a fine-pitch pad get the board's narrowest class width; E413 "scoped": only the nets listed for this board in data/neck_walled_pins.json
        from router.fr_keepout import neck_walled
        text, info["neck_walled"] = neck_walled.apply(text, sexpr.parse_file(inp), minima.get("min_track_width", 0.0), neck_walled.scoped_nets(inp))
    if os.environ.get("PCB_DRU_NECK") == "1":  # E555 (default off): the board's own .kicad_dru net width rules narrower than the DSN class width
        from router.fr_keepout import dru_neck
        text, info["dru_neck"] = dru_neck.apply(text, sexpr.parse_file(inp), inp)
    if os.environ.get("PCB_E177") in ("model", "plain"):  # E177 (default off): early layer change (a via beside the pad) for the top 30 picks
        from router.fr_keepout import e177
        text, info["e177"] = e177.apply(text, inp, max(minima.get("min_clearance", 0.0), clr_floor, 0.2))
    reroute.LAYER_PLAN = None
    if os.environ.get("PCB_LAYER_PLAN") == "1":  # E142 (default off): in-order bundle nets on one layer, their crossers on the other
        from router.fr_keepout import e142_layers
        info["layer_plan"] = _e142_plan(inp, text)
        text = info["layer_plan"].pop("_text")
    if BUNDLE_FIRST:  # pcb-foii: nets of predicted bundles first in the DSN network section
        from router.fr_keepout import bundles, netorder
        data = bundles.compute_sub(inp)
        info["bundle_first"] = {"bundles": len((data or {}).get("bundles", []))}
        if data:
            text, info["bundle_first"]["nets_moved"] = netorder.reorder(text, data["bundles"])
    if widthfirst.ENABLED:  # pcb-qehh (v39): widened nets first in the DSN network section
        text, info["widest_first"] = widthfirst.reorder(text)
    pw_info = None
    if powerfirst.applies(inp):  # E095: power trunks of our own first, Freerouting routes the signals around them
        text, pw_info = powerfirst.prepare(board, text, work)
        info["power_first"] = pw_info
        if pw_info.get("applied"):
            shutil.copyfile(work / "power.kicad_pcb", out)
            snaps.snap(out, "power_trunks")
    rb_info = None
    if ribbon.ENABLED:  # E274: unequal-pitch bundles laid as fixed narrow ribbons, Freerouting fans the ends
        from router.fr_keepout import lane_ribbon
        lane_ribbon.LAY_S = max(300.0, lane_ribbon.LAY_SHARE * budget_s)  # E313: lay limit is a share of the board budget
        text, rb_info = ribbon.prepare(board, text, work)
        info["narrow_ribbon"] = rb_info
        if rb_info.get("applied"):
            shutil.copyfile(work / "ribbon.kicad_pcb", out)
            snaps.snap(out, "ribbons")
    ses1_text = ""
    if STAGED:
        from router.fr_keepout import bundles, staged
        data = bundles.compute_sub(inp)
        keep = staged.bundle_nets((data or {}).get("bundles", []))
        if os.environ.get("E286_STAGE1_NETS_FILE"):  # E286 (default off): stage 1 routes these nets (oracle hard set) instead
            keep = set(Path(os.environ["E286_STAGE1_NETS_FILE"]).read_text().split("\n")) - {""}
        info["staged"] = {"bundle_nets": len(keep)}
        left1, jt1 = base.plan(budget_s, time.monotonic() - t0)
        if keep and jt1 >= 15:
            dsn1, ses1 = work / "stage1.dsn", work / "stage1.ses"
            dsn1.write_text(staged.only_nets(text, keep))
            sh1 = float(os.environ.get("E482_STAGE1_SHARE", "0")) or 1 / 3  # E482: stage-1 time share (default a third)
            cmd1 = [str(base.FREEROUTING), "-de", str(dsn1), "-do", str(ses1), "-mt", str(base.THREADS),
                    f"--router.job_timeout={base._hms(int(jt1 * sh1))}"]
            if NO_FANOUT:
                cmd1.append("--router.fanout.enabled=false")
            with open(work / "freerouting-stage1.log", "w") as log:
                try:
                    subprocess.run(cmd1, stdout=log, stderr=subprocess.STDOUT, timeout=left1 * sh1, cwd=work)
                except subprocess.TimeoutExpired:
                    info["staged"]["stage1_killed"] = True
            sc1 = base._SCORE.findall((work / "freerouting-stage1.log").read_text(errors="replace"))
            if sc1:
                info["staged"]["stage1_unrouted"] = int(sc1[-1][1])
            if ses1.exists() and ses1.stat().st_size > 0:
                ses1_text = ses1.read_text()
                wiring = staged.fixed_wiring(ses1_text)
                info["staged"]["fixed_items"] = len(wiring.splitlines())
                text = staged.with_wiring(text, wiring)
    if os.environ.get("PCB_E428") == "1" and not ses1_text:  # E428 (default off): stage 1 = nets inside one block, whole board; stage 2 = all nets, stage-1 copper kept as normal wires
        from router.fr_keepout import blockfirst, staged
        bf = blockfirst.load(inp)
        info["block_first"] = {"split": bool(bf)}
        if bf:
            tok = staged.net_tokens(text)
            keep = {n for n in bf["intra"] if n in tok}
            info["block_first"].update({"intra_nets": len(bf["intra"]), "in_dsn": len(keep)})
            left1, jt1 = base.plan(budget_s, time.monotonic() - t0)
            share1 = float(os.environ.get("PCB_E428_SHARE", "0.3"))  # stage 1 gets this share of the time left; stage 2 gets the rest
            if keep and jt1 >= 15:
                dsn1, ses1 = work / "stage1.dsn", work / "stage1.ses"
                passes = [(keep, None)]
                big = None
                if os.environ.get("PCB_E450") == "1":  # E450 (default off): each block's in-block nets on ONE signal layer, alternating F.Cu/B.Cu by block order; the other layer is a board-wide keepout in that pass
                    order = sorted(set(bf["net_block"].values()))
                    lay = {b_: ("F.Cu", "B.Cu")[i % 2] for i, b_ in enumerate(order)}
                    passes = []
                    for L in ("F.Cu", "B.Cu"):
                        g = {n for n in keep if lay.get(bf["net_block"].get(n)) == L}
                        if g:
                            passes.append((g, "B.Cu" if L == "F.Cu" else "F.Cu"))
                    bx = list(bf["box"].values())
                    big = (min(v[0] for v in bx) - 30, min(v[1] for v in bx) - 30, max(v[2] for v in bx) + 30, max(v[3] for v in bx) + 30)
                    info["block_first"]["e450_passes"] = [(len(g), o) for g, o in passes]
                wiring_all, text_cur = [], text
                share_p = share1 / max(1, len(passes))
                for pi, (g, other) in enumerate(passes):
                    tt = text_cur
                    if other:
                        tt = keepout.patch_dsn(tt, [{"layer": other, "box": big}])
                    dsn1.write_text(staged.only_nets(tt, g))
                    if ses1.exists():
                        ses1.unlink()
                    cmd1 = [str(base.FREEROUTING), "-de", str(dsn1), "-do", str(ses1), "-mt", str(base.THREADS),
                            f"--router.job_timeout={base._hms(max(5, int(jt1 * share_p)))}"]
                    if NO_FANOUT:
                        cmd1.append("--router.fanout.enabled=false")
                    t1 = time.monotonic()
                    lg1 = work / ("freerouting-stage1.log" if len(passes) == 1 else f"freerouting-stage1-{pi}.log")
                    with open(lg1, "w") as log:
                        try:
                            subprocess.run(cmd1, stdout=log, stderr=subprocess.STDOUT, timeout=left1 * share_p, cwd=work)
                        except subprocess.TimeoutExpired:
                            info["block_first"]["stage1_killed"] = True
                    info["block_first"]["stage1_s"] = round(info["block_first"].get("stage1_s", 0) + time.monotonic() - t1, 1)
                    sc1 = base._SCORE.findall(lg1.read_text(errors="replace"))
                    if sc1:
                        info["block_first"]["stage1_unrouted"] = info["block_first"].get("stage1_unrouted", 0) + int(sc1[-1][1])
                    if ses1.exists() and ses1.stat().st_size > 0:
                        w = staged.fixed_wiring(ses1.read_text(), to_dsn=True, tokens=tok)
                        wiring_all.append(w)
                        text_cur = staged.with_wiring(text_cur, w)  # a later pass sees it as fixed copper
                if wiring_all:
                    wiring = blockfirst.route_wiring("\n".join(wiring_all))
                    info["block_first"]["wires_kept"] = len(wiring.splitlines())
                    text = staged.with_wiring(text, wiring)   # normal wires: ses1_text stays empty, so no merge_ses
    if REGIONS and not ses1_text:
        from router.fr_keepout import regions, staged
        pd = regions.pad_dump(inp)
        if pd["pads"] <= regions.MIN_PADS:
            info["regions"] = {"skipped": "pads<=250"}
        else:
            sp = regions.split(pd["nets"])
            ses1_text, info["regions"] = regions.run(
                text, sp, work, regions.CAP_FRACTION * budget_s - (time.monotonic() - t0), NO_FANOUT)
            if ses1_text:
                wiring = staged.fixed_wiring(ses1_text, to_dsn=True, tokens=staged.net_tokens(text))
                info["regions"]["fixed_items"] = len(wiring.splitlines())
                text = staged.with_wiring(text, wiring)
    if os.environ.get("E322_TRUNKS") or os.environ.get("PCB_E329") == "1":  # E322 s3 (default off): per-wire trunk copper goes in the DSN as fixed wire, back on the board after import; E329: plan looked up per board in data/trunks, movable
        from router.fr_keepout import trunk_fix
        _tpl = trunk_fix.plan_for(inp, work=work / "e369-plan", budget_s=budget_s)
        if _tpl:
            text, info["trunks"] = trunk_fix.apply(text, json.loads(Path(_tpl).read_text()))
        else:
            info["trunks"] = "no plan for this board"
        if _tpl and os.environ.get("E487_LOCK_BUS") == "1":  # E487: the plan's fix-type copper wins legalize clashes and is exempt from dangling clean-up
            from router.fr_keepout import dangling as _dg
            _pl = json.loads(Path(_tpl).read_text())
            for _s in _pl.get("segments", []):
                if _s.get("type") == "fix":
                    _pa, _pb = (round(_s["a"][0], 3), round(_s["a"][1], 3)), (round(_s["b"][0], 3), round(_s["b"][1], 3))
                    legalize.LOCKED.add((_s["layer"], min(_pa, _pb), max(_pa, _pb)))
            for _v in _pl.get("vias", []):
                if _v.get("type") == "fix":
                    legalize.LOCKED_VIAS.add((round(_v["at"][0], 3), round(_v["at"][1], 3)) if "at" in _v else (round(_v["x"], 3), round(_v["y"], 3)))
            _dg.EXEMPT_SEGS.update(legalize.LOCKED)
            _dg.EXEMPT_VIAS.update(legalize.LOCKED_VIAS)
            print("E487 bus lock: %d segs %d vias" % (len(legalize.LOCKED), len(legalize.LOCKED_VIAS)), flush=True)
        print("E329 trunk plan:", (Path(_tpl).name + " " + str(info["trunks"])) if _tpl else "none", flush=True)
    if os.environ.get("E201_NETS_FILE"):  # E201 (default off): only the nets listed in this file stay in the network; the rest are plain obstacles
        from router.fr_keepout import staged as _st201
        text = _st201.only_nets(text, set(Path(os.environ["E201_NETS_FILE"]).read_text().split("\n")) - {""})
    dsn.write_text(text)
    if rb_info and rb_info.get("applied") and ribbon.LANE and os.environ.get("E308_ARM"):  # E308: copper on the board vs copper in the DSN
        from router.fr_keepout import lane_ribbon as _l308
        if _l308.ARM == "B":
            rb_info["stripped_ungated"] = _l308.strip_ungated(work)
        rb_info["export_check"] = _l308.export_check(work, text)
        print("E308 export check", rb_info["export_check"], flush=True)
    info["minima"] = minima
    info["keepouts"] = len(items)
    left, job_timeout = ((lambda b, e: e105.plan_floor(b, e, base.plan)) if e105.enabled() else base.plan)(
        budget_s - RIPUP_RESERVE_S, time.monotonic() - t0)
    if ceil_split.enabled(budget_s) and job_timeout >= 5:   # E536: Freerouting stops at the end of its last full pass
        job_timeout = ceil_split.fr_job_s(budget_s, job_timeout)
        left = min(left, job_timeout + max(10.0, 0.02 * job_timeout))
        info["e536_fr_job_s"] = job_timeout
    info["freerouting_cap_s"], info["job_timeout_s"] = round(left, 1), job_timeout
    if job_timeout >= 5:
        cmd = [str(base.FREEROUTING), "-de", str(dsn), "-do", str(ses), "-mt", str(base.THREADS),
               f"--router.job_timeout={base._hms(job_timeout)}"]
        if NO_FANOUT:
            cmd.append("--router.fanout.enabled=false")
        cmd += reroute.EXTRA_FR_ARGS
        if e143_settings.enabled():  # E143 (default off): via cost, direction cost, plane layers closed
            cmd += e143_settings.args(work, text, sexpr.parse_file(inp))
            info["e143"] = dict(e143_settings.args.info)
        info["extra_fr_args"] = list(reroute.EXTRA_FR_ARGS)
        info["no_fanout"] = NO_FANOUT
        info["jvm_heap"] = os.environ.get("JAVA_TOOL_OPTIONS") or "default (tools/freerouting sets no -Xmx)"
        with open(work / "freerouting.log", "w") as log:
            try:
                subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, timeout=left, cwd=work)
                info["freerouting_exit"] = "ok"
            except subprocess.TimeoutExpired:
                info["freerouting_exit"] = "killed"
        # E380: Freerouting can exit ok with no session (E379): run it once more on the same DSN for the time left
        if not (ses.exists() and ses.stat().st_size > 0):
            left2, jt2 = ((lambda b, e: e105.plan_floor(b, e, base.plan)) if e105.enabled() else base.plan)(
                budget_s - RIPUP_RESERVE_S, time.monotonic() - t0)
            info["no_session_first"] = {"log_tail": (work / "freerouting.log").read_text(errors="replace")[-300:]}
            shutil.copyfile(work / "freerouting.log", work / "freerouting.first.log")
            if jt2 >= 5:
                cmd2 = [c for c in cmd if not c.startswith("--router.job_timeout=")] + [f"--router.job_timeout={base._hms(jt2)}"]
                with open(work / "freerouting.log", "w") as log:
                    try:
                        subprocess.run(cmd2, stdout=log, stderr=subprocess.STDOUT, timeout=left2, cwd=work)
                        info["freerouting_retry_exit"] = "ok"
                    except subprocess.TimeoutExpired:
                        info["freerouting_retry_exit"] = "killed"
        if ses1_text and ses.exists() and ses.stat().st_size > 0:
            from router.fr_keepout import staged
            ses.write_text(staged.merge_ses(ses.read_text(), ses1_text))
        scores = base._SCORE.findall((work / "freerouting.log").read_text(errors="replace"))
        if scores:
            info["fr_final"] = {"score": float(scores[-1][0]), "unrouted": int(scores[-1][1]),
                                "violations": int(scores[-1][2])}
    if ses.exists() and ses.stat().st_size > 0:
        txt, info["ses_widened"] = keepout.clamp_ses(ses.read_text(), minima["min_track_width"])
        if reroute.NET_WIDTH:  # v25 (pcb-qckl): the first pass's wires too, at the DSN class width
            txt, info["ses_class_widened"] = keepout.widen_ses_to_class(txt, dsn.read_text())
            info["ses_widened"] += info["ses_class_widened"]
        if info["ses_widened"]:
            ses.write_text(txt)
        if ribbon.LANE and rb_info and rb_info.get("applied"):  # E278: stand-ins and split nets are not on the board
            from router.fr_keepout import lane_ribbon
            ses.write_text(lane_ribbon.fix_ses(ses.read_text(), lane_ribbon.real_tokens(work)))
        if ribbon.LANE and rb_info and rb_info.get("applied"):  # E278: stand-ins and split nets are not on the board
            from router.fr_keepout import lane_ribbon
            ses.write_text(lane_ribbon.fix_ses(ses.read_text(), lane_ribbon.real_tokens(work)))
        if ribbon.FORCED and rb_info and rb_info.get("standins"):  # E276: stand-in pads are not on the board
            from router.fr_keepout import ribbon_standin
            ses.write_text(ribbon_standin.strip_ses(ses.read_text()))
        res = kicad_py.run("import-ses", board, ses, out)
        info["import"] = {k: v for k, v in res.items() if k != "ok"}
        if pw_info and pw_info.get("applied"):
            pw_info["merged"] = powerfirst.merge_back(out, work)
        if rb_info and rb_info.get("applied"):
            from router.fr_keepout import lane_ribbon as _lk
            if ribbon.LANE and os.environ.get("E279_FULL") != "1" and not _lk.KEEP:  # E279 s3: applied lanes only, between stand-ins
                from router.fr_keepout import lane_ribbon as _lr
                rb_info["trimmed_segments"] = _lr.trim_ribbon(work)
            if ribbon.LANE and _lk.KEEP:  # E289: lane copper is locked in legalize/reroute
                legalize.LOCKED.update(_lk.locked_keys(work))
                rb_info["locked_segments"] = len(legalize.LOCKED)
            rb_info["merged"] = ribbon.merge_back(out, work)
        if os.environ.get("E322_TRUNKS") and (os.environ.get("E329_TRUNK_TYPE", "fix") == "fix" or os.environ.get("E477_MIXED") == "1"):  # movable trunks (E329) are already in FR's result
            _r = subprocess.run([ribbon.PY, "-m", "router.fr_keepout.trunk_fix", "merge", str(out), os.environ["E322_TRUNKS"]],
                                capture_output=True, text=True, timeout=120)
            info["trunks_merged"] = _r.stdout.strip()[-80:]
        info["output"] = "routed"
        snaps.snap(out, "import")
        if budget_s - (time.monotonic() - t0) >= LEGALIZE_MIN_S:
            shutil.copyfile(inp, work / "input.kicad_pcb")
            for ext in (".kicad_pro", ".kicad_dru"):
                if inp.with_suffix(ext).exists():
                    shutil.copyfile(inp.with_suffix(ext), work / f"input{ext}")
            info["legalize"] = legalize.legalize(out, work / "input.kicad_pcb")
            if os.environ.get("PCB_MARGIN_TRIGGER"):   # E524
                _TRIG.update(deletions=info["legalize"].get("deleted"), threshold=int(float(os.environ["PCB_MARGIN_TRIGGER"])), legalize_done_s=round(time.monotonic() - t0, 1))
                if margin_trigger_fires(info["legalize"].get("deleted") or 0, os.environ.get("PCB_MARGIN_RESTARTED") == "1"):
                    raise MarginRestart()
            mask_spots = info["legalize"].pop("spots", [])
            st = legalize.clear_starved(out, board, ses, work / "input.kicad_pcb")
            spots = st.pop("spots", []) + mask_spots
            info["starved"] = st
            if info["starved"]["deleted"]:  # drop the stubs the deletion left dangling
                info["legalize2"] = legalize.legalize(out, work / "input.kicad_pcb")
            snaps.snap(out, "legalize")
            rolled = False
            if os.environ.get("E298_ROLLBACK") == "1" and rb_info and rb_info.get("applied") and (work / "lanes.json").exists():
                from router.fr_keepout import lane_rollback  # E298 (default off): lanes not joined pad to pad go; their nets re-route
                shutil.copyfile(out, work / "pre_rollback.kicad_pcb")
                info["rollback"] = lane_rollback.run(out, work)
                rolled = bool(info["rollback"].get("rolled_n"))
                snaps.snap(out, "rollback")
            nothing = (info.get("fr_final", {}).get("unrouted", 1) == 0 and not info["legalize"]["deleted"]
                       and not st["deleted"] and not spots and not rolled)
            if REROUTE and nothing:
                info["reroute"] = {"skipped": "nothing to reroute"}
            elif REROUTE and ceil_split.enabled(budget_s) and not rolled:
                info["reroute"] = {"skipped": "E536: ceil split"}
            elif REROUTE and e105.skip_reroute(budget_s) and not rolled:
                info["reroute"] = {"skipped": "E108: budget above 600 s"}
            elif (REROUTE and not spots and budget_s - (time.monotonic() - t0) - REROUTE_MARGIN_S < REROUTE_NOSPOT_MIN_S):
                # v18: bms-c1 v17: 0 spots, 3 s Freerouting job, 21 s spent, score unchanged
                info["reroute"] = {"skipped": "no spots, little time"}
            elif REROUTE:
                reroute.EARLY_T0 = t0
                info["reroute"] = reroute.reroute(out, board, work / "input.kicad_pcb", inp, work, spots,
                                                  budget_s - (time.monotonic() - t0) - REROUTE_MARGIN_S, NO_FANOUT,
                                                  clr_floor=clr_floor)
            if rolled and (work / "pre_rollback.kicad_pcb").exists():  # E298: keep the rollback only if it ends no worse
                try:
                    pre = reroute._score(work / "pre_rollback.kicad_pcb", work / "input.kicad_pcb", work)
                    post = reroute._score(out, work / "input.kicad_pcb", work)
                    info["rollback"]["score_pre"], info["rollback"]["score_post"] = pre, post
                    if post > pre:
                        shutil.copyfile(work / "pre_rollback.kicad_pcb", out)
                        info["rollback"]["reverted"] = True
                except Exception as e:  # noqa: BLE001
                    info["rollback"]["score_error"] = str(e)[:100]
            snaps.snap(out, "reroute")
            if (os.environ.get("E298_ROUND2") == "1" and os.environ.get("E298_ROLLBACK") == "1" and rolled
                    and (work / "lanes.json").exists()):
                # E298 round 2 (default off): lanes still open take their ribbon neighbours out too; one more pass
                try:
                    shutil.copyfile(out, work / "pre_round2.kicad_pcb")
                    r2 = lane_rollback.run(out, work, neighbours=True)
                    info["round2"] = r2
                    if r2.get("rolled_n") and r2.get("open_n"):
                        info["round2"]["reroute"] = reroute.reroute(
                            out, board, work / "input.kicad_pcb", inp, work, [],
                            budget_s - (time.monotonic() - t0) - REROUTE_MARGIN_S, NO_FANOUT, clr_floor=clr_floor)
                    pre = reroute._score(work / "pre_round2.kicad_pcb", work / "input.kicad_pcb", work)
                    post = reroute._score(out, work / "input.kicad_pcb", work)
                    info["round2"]["score_pre"], info["round2"]["score_post"] = pre, post
                    if post > pre or not r2.get("open_n"):
                        shutil.copyfile(work / "pre_round2.kicad_pcb", out)
                        info["round2"]["reverted"] = True
                except Exception as e:  # noqa: BLE001
                    info["round2"] = {"error": str(e)[:120]}
                    if (work / "pre_round2.kicad_pcb").exists():
                        shutil.copyfile(work / "pre_round2.kicad_pcb", out)
                snaps.snap(out, "round2")
            if (os.environ.get("E299_ESCALATE") == "1" and os.environ.get("E298_ROLLBACK") == "1" and rolled
                    and (work / "lanes.json").exists()):
                # E299 round 3 (default off): buses with a lane still open go out whole with the nets in their corridor
                try:
                    shutil.copyfile(out, work / "pre_round3.kicad_pcb")
                    sites = None
                    if os.environ.get("E299_SITE") == "1":  # step 5: lane nets around each open connection's pads go out too
                        from eval import drc as _drc
                        rep = _drc.run(out, rules_from=work / "input.kicad_pcb", return_report=True)["report"]
                        sites = [[[it["pos"]["x"], it["pos"]["y"]] for it in u["items"][:2]]
                                 for u in rep.get("unconnected_items") or [] if len(u.get("items") or []) >= 2]
                    r3 = lane_rollback.run(out, work, whole_bus=True, sites=sites)
                    info["round3"] = r3
                    if r3.get("rolled_n") and r3.get("open_n"):
                        info["round3"]["reroute"] = reroute.reroute(
                            out, board, work / "input.kicad_pcb", inp, work, [],
                            budget_s - (time.monotonic() - t0) - REROUTE_MARGIN_S, NO_FANOUT, clr_floor=clr_floor)
                    pre = reroute._score(work / "pre_round3.kicad_pcb", work / "input.kicad_pcb", work)
                    post = reroute._score(out, work / "input.kicad_pcb", work)
                    info["round3"]["score_pre"], info["round3"]["score_post"] = pre, post
                    if post >= pre or not r3.get("open_n"):  # kept only if strictly better
                        shutil.copyfile(work / "pre_round3.kicad_pcb", out)
                        info["round3"]["reverted"] = True
                except Exception as e:  # noqa: BLE001
                    info["round3"] = {"error": str(e)[:120]}
                    if (work / "pre_round3.kicad_pcb").exists():
                        shutil.copyfile(work / "pre_round3.kicad_pcb", out)
                snaps.snap(out, "round3")
            if budget_s - (time.monotonic() - t0) >= STUB_MIN_S:
                info["stub"] = stub.stub_starved(out, work / "input.kicad_pcb", minima["min_track_width"],
                                                 t0 + budget_s - STUB_MARGIN_S)
            snaps.snap(out, "stub")
            if STITCH and budget_s - (time.monotonic() - t0) >= STUB_MIN_S:
                try:
                    info["stitch"] = stitch.stitch(out, work / "input.kicad_pcb", t0 + budget_s - STUB_MARGIN_S, work)
                except Exception as e:  # the stitch pass is optional: never lose the routed board to it
                    info["stitch"] = {"error": f"{type(e).__name__}: {str(e)[:150]}"}
            snaps.snap(out, "stitch")
            if FALLBACK and budget_s - (time.monotonic() - t0) >= fallback.MIN_S + FALLBACK_MARGIN_S:
                info["fallback_start_s"] = round(time.monotonic() - t0, 1)
                if POST_RETRIES > 0:  # pcb-oz62 (v43): the state a post-retry restores
                    shutil.copyfile(out, work / "pre_fallback.kicad_pcb")
                try:
                    info["fallback"] = fallback.fallback(out, work / "input.kicad_pcb", _fb_deadline(t0, budget_s))
                except Exception as e:  # optional pass: never lose the routed board to it
                    info["fallback"] = {"error": f"{type(e).__name__}: {str(e)[:150]}"}
                info["fallback_s"] = round(time.monotonic() - t0 - info["fallback_start_s"], 1)
            snaps.snap(out, "fallback")
            if LEARNED_VIAS:  # E084 (opt-in --learned-vias): grouped-via finisher with the network's via spots
                try:
                    from router.finish import learned_stage
                    info["learned_vias"] = learned_stage.learned_vias(
                        out, inp, work, t0 + budget_s - FALLBACK_MARGIN_S)
                    print("learned-vias: %s" % json.dumps(info["learned_vias"]), file=sys.stderr, flush=True)
                except Exception as e:  # optional pass: never lose the routed board to it
                    info["learned_vias"] = {"error": f"{type(e).__name__}: {str(e)[:150]}"}
                snaps.snap(out, "learned-vias")
            if repair.ENABLED:  # v26 (pcb-4mam), default off
                try:
                    info["repair"] = repair.repair(out, work / "input.kicad_pcb", work,
                                                   t0 + budget_s - FALLBACK_MARGIN_S, no_fanout=NO_FANOUT)
                except Exception as e:  # optional pass: never lose the routed board to it
                    info["repair"] = {"error": f"{type(e).__name__}: {str(e)[:150]}"}
            if repair.FR_RIPUP or GRID_RIPUP:  # v29 (pcb-gq13), default off; GRID_RIPUP pcb-e8ir
                try:
                    from eval import metrics as _m
                    from router.fr_keepout import ripup as _rip

                    def _key(p):
                        if repair.FR_RIPUP_DRC:  # v35 (pcb-i5ps): the candidate has no required list, tiers() errors -> (0,0,0)
                            return reroute._score(p, work / "input.kicad_pcb", work)
                        t = _m.tiers(inp, p)
                        rj = t["detail"].get("required_joins") or {}
                        return (t["T1_shorts"] or 0, (rj.get("suite_nets") or 0) - (rj.get("made") or 0),
                                t["T3_drc_errors"] or 0)
                    if GRID_RIPUP:
                        gdl = min(t0 + budget_s - FALLBACK_MARGIN_S, time.monotonic() + (budget_s if shares.WINDOW else shares.share(GRID_RIPUP_S, budget_s) if shares.ENABLED else GRID_RIPUP_S))
                        info["grid_ripup"] = _rip.ripup(out, work / "input.kicad_pcb", work, gdl, _key)
                        print("grid_ripup: attempts=%d kept=%d" % (len(info["grid_ripup"]["attempts"]),
                              info["grid_ripup"]["kept"]), file=sys.stderr, flush=True)
                    if repair.FR_RIPUP:
                        info["fr_ripup"] = _rip.ripup_fr(out, work / "input.kicad_pcb", work,
                                                         t0 + budget_s - FALLBACK_MARGIN_S, _key, NO_FANOUT)
                except Exception as e:  # optional pass: never lose the routed board to it
                    info["fr_ripup"] = {"error": f"{type(e).__name__}: {str(e)[:150]}"}
            snaps.snap(out, "fr-ripup")
            if bundle_ripup.ENABLED:  # pcb-15lw (grouping-model-v1), default off
                try:
                    from router.fr_keepout import bundles as _b
                    info["bundle_ripup"] = bundle_ripup.bundle_ripup(
                        out, work / "input.kicad_pcb", work, t0 + budget_s - FALLBACK_MARGIN_S,
                        _b.compute_sub(inp) if budget_s - (time.monotonic() - t0) > bundle_ripup.MIN_S + 25 else None)
                except Exception as e:  # optional pass: never lose the routed board to it
                    info["bundle_ripup"] = {"error": f"{type(e).__name__}: {str(e)[:150]}"}
            if shares.WINDOW:  # E102: the stages that connected run again while time is left
                info["again"] = _again(info, inp, out, work, t0, budget_s)
        else:
            info["legalize"] = "skipped (time)"
    else:
        info["total_s"] = round(time.monotonic() - t0, 2)
        # E380: never lose the board: keep the input copper (pre-FR) so the run still scores
        shutil.copyfile(inp, out)
        info["output"] = "no session: input kept"
        info["error"] = "Freerouting wrote no session twice; see " + str(work / "freerouting.log")
        print(json.dumps(info), file=sys.stderr, flush=True)
    out.with_suffix(".kicad_prl").unlink(missing_ok=True)
    info["total_s"] = round(time.monotonic() - t0, 2)
    return info


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--no-reroute" in a:
        a.remove("--no-reroute")
        REROUTE = False
    if "--no-stitch" in a:
        a.remove("--no-stitch")
        STITCH = False
    if "--no-fallback" in a:
        a.remove("--no-fallback")
        FALLBACK = False
    if "--time-shares" in a:
        a.remove("--time-shares")
        TIME_SHARES = True
    if "--learned-vias" in a:
        a.remove("--learned-vias")
        LEARNED_VIAS = True
    if "--e108-time" in a:  # E108 (v52): both time switches, as the e108 launcher set them in the environment
        a.remove("--e108-time")
        os.environ["PCB_E105_FR_TIME"] = "1"
        os.environ["PCB_E108_NO_REROUTE"] = "1"
    if "--progress-window" in a:
        a.remove("--progress-window")
        PROGRESS_WINDOW = True
    if "--board-rules" in a:
        a.remove("--board-rules")
        board_rules.ENABLED = True
    if "--mask-clearance" in a:
        a.remove("--mask-clearance")
        MASK_CLEARANCE = True
    if "--grid-rules" in a:
        a.remove("--grid-rules")
        fallback.GRID_RULES = True
    if "--grid-net-width" in a:
        a.remove("--grid-net-width")
        fallback.GRID_NET_WIDTH = True
    if "--grid-fine" in a:  # v36 (pcb-nbpp)
        a.remove("--grid-fine")
        fallback.GRID_FINE = True
    if "--group-source" in a:  # pcb-ldt0 step 5: opt-in group source for --bundle-order / --fr-bundle-first
        k = a.index("--group-source")
        from router.fr_keepout import bundles as _bg
        _bg.GROUP_SOURCE = a[k + 1]
        del a[k:k + 2]
    if "--bundle-order" in a:
        a.remove("--bundle-order")
        fallback.BUNDLE_ORDER = True
    if "--bundle-ripup" in a:  # pcb-15lw
        a.remove("--bundle-ripup")
        bundle_ripup.ENABLED = True
    if "--fr-staged" in a:
        a.remove("--fr-staged")
        STAGED = True
    if "--fr-regions" in a:
        a.remove("--fr-regions")
        REGIONS = True
    if "--fr-bundle-first" in a:
        a.remove("--fr-bundle-first")
        BUNDLE_FIRST = True
    if "--grid-legal" in a:
        a.remove("--grid-legal")
        fallback.GRID_LEGAL = True
    if "--reroute-net-width" in a:
        a.remove("--reroute-net-width")
        reroute.NET_WIDTH = True
    if "--reroute-early" in a:  # v32 (pcb-vfti): reroute stage ends by 55% of the budget when over 8 are open
        a.remove("--reroute-early")
        reroute.EARLY_AT_S = 0.55 * float(a[2]) if len(a) > 2 else 165.0
    if "--repair" in a:
        a.remove("--repair")
        repair.ENABLED = True
    if "--fr-ripup" in a:
        a.remove("--fr-ripup")
        repair.FR_RIPUP = True
    if "--fr-ripup-drc" in a:  # v35 (pcb-i5ps): rip-up scored by the DRC score (shorts, unconnected, errors)
        a.remove("--fr-ripup-drc")
        repair.FR_RIPUP_DRC = True
    if "--grid-ripup" in a:  # pcb-e8ir
        a.remove("--grid-ripup")
        GRID_RIPUP = True
    if "--ripup-reserve" in a:  # pcb-e8ir
        i = a.index("--ripup-reserve")
        RIPUP_RESERVE_S = float(a[i + 1])
        del a[i:i + 2]
    if "--widest-first" in a:  # pcb-qehh (v39)
        a.remove("--widest-first")
        widthfirst.ENABLED = True
    if "--dangling-keep-connected" in a:  # pcb-7ji9 (v42)
        a.remove("--dangling-keep-connected")
        globals()["DANGLING_KEEP"] = True
    if "--lane-keep-connected" in a:  # E293
        a.remove("--lane-keep-connected")
        globals()["LANE_KEEP_CONNECTED"] = True
    if "--dangling-trim-overhang" in a:  # pcb-fvf0 (v45)
        a.remove("--dangling-trim-overhang")
        globals()["DANGLING_TRIM"] = True
    if "--post-retries" in a:  # pcb-oz62 (v43)
        i = a.index("--post-retries")
        globals()["POST_RETRIES"] = int(a[i + 1])
        del a[i:i + 2]
    if "--bundle-finish-chain" in a:  # E067: only read together with --bundle-finish
        a.remove("--bundle-finish-chain")
        bundle_step.CHAIN = True
    if "--bundle-finish" in a:  # E066
        a.remove("--bundle-finish")
        bundle_step.ENABLED = True
    if "--lane-ribbon" in a:  # E278 (replaces --narrow-ribbon); E284: optional value off|all|gated
        i = a.index("--lane-ribbon")
        mode = "all"
        if i + 1 < len(a) and a[i + 1] in ("off", "all", "gated"):
            mode = a.pop(i + 1)
        a.remove("--lane-ribbon")
        if mode != "off":
            ribbon.ENABLED = True
            ribbon.LANE = True
        if mode == "gated":
            from router.fr_keepout import lane_ribbon as _lg
            _lg.GATED = True
    if "--lane-keep" in a:  # E289: needs --lane-ribbon
        a.remove("--lane-keep")
        from router.fr_keepout import lane_ribbon as _lk0
        _lk0.KEEP = True
    if "--lane-gate" in a:  # E284: gate json from scripts/e284_gate.py (marked nets); used with --lane-ribbon gated
        i = a.index("--lane-gate")
        from router.fr_keepout import lane_ribbon as _lg
        _lg.GATE_FILE = a[i + 1]
        del a[i:i + 2]
    if "--lane-ribbon" in a:  # E278 (instead of --narrow-ribbon)
        a.remove("--lane-ribbon")
        ribbon.ENABLED = True
        ribbon.LANE = True
    if "--forced-start" in a:  # E276 (with --narrow-ribbon)
        a.remove("--forced-start")
        ribbon.FORCED = True
    if "--narrow-ribbon" in a:  # E274
        a.remove("--narrow-ribbon")
        ribbon.ENABLED = True
    if "--power-first" in a:  # E095
        a.remove("--power-first")
        powerfirst.ENABLED = True
    if "--retry-left" in a:  # pcb-n5fn (v40)
        a.remove("--retry-left")
        globals()["RETRY_LEFT"] = True
    if "--detour-retry" in a:  # pcb-w016 (v48)
        a.remove("--detour-retry")
        detour.RETRY = True
    if "--detour-pour" in a:  # pcb-r0xj (v47)
        a.remove("--detour-pour")
        detour.ENABLED = True
    if "--power-pour-after" in a:  # pcb-axzf (v39)
        a.remove("--power-pour-after")
        globals()["POUR_AFTER"] = True
    if "--power-pour" in a:  # pcb-s3wl (v38)
        a.remove("--power-pour")
        pour.ENABLED = True
    if "--dangling-clean" in a:  # pcb-bcw0 step 6
        a.remove("--dangling-clean")
        DANGLING_CLEAN = True
    if "--finisher" in a:  # pcb-bcw0
        i = a.index("--finisher")
        FINISH_S = float(a[i + 1])
        del a[i:i + 2]
    if "--via-price-second" in a:  # pcb-cjgt (tidy-small-v1)
        i = a.index("--via-price-second")
        globals()["VIA2_COST"] = int(a[i + 1])
        del a[i:i + 2]
    if "--dir-prices-second" in a:  # pcb-48oi
        i = a.index("--dir-prices-second")
        globals()["DIR2_ARGS"] = [x for x in a[i + 1].split(",") if x]
        del a[i:i + 2]
    if "--opt-threshold-second" in a:  # pcb-n9um
        i = a.index("--opt-threshold-second")
        globals()["OPT2_THR"] = float(a[i + 1])
        del a[i:i + 2]
    if "--fr-via-cost" in a:  # tidy-small (pcb-7rus): Freerouting's via cost for every run; default off
        i = a.index("--fr-via-cost")
        reroute.EXTRA_FR_ARGS.append(f"--router.scoring.via_costs={int(a[i + 1])}")
        del a[i:i + 2]
    if "--fanout" in a:
        a.remove("--fanout")
        NO_FANOUT = False
    print(json.dumps(route(a[0], a[1], float(a[2]), int(a[3]) if len(a) > 3 else 0)))
