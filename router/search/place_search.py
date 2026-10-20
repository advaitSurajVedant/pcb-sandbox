"""joint-search v2, place mode (pcb-bq5): choose among placer settings by the pinned router's result.

    python -m router.search.place_search INPUT.kicad_pcb FIXED.json OUT.kicad_pcb --budget-s N

State 0 = the registered placement-v4 placer's output (router/candidates/placement.json flags). Place move
"re-place" = the same placer at another setting (SETTINGS, fixed before any table). Value of a state = the pinned
inner router's result on that placement as router.search.loop.value gives it: (shorts, unconnected, errors),
smaller wins; a state is kept only if strictly better than the best so far (a tie stays with the earlier state).
OUT is the chosen placement exactly as the placer wrote it (no tracks, no vias). Nothing under router/place/ or
router/fr_keepout/ is edited.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import signal
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from router.search import open_moves as om_mod  # noqa: E402
MARGIN_S = 25.0          # kept at the end (copy, bookkeeping)
VALUE_EST_S = 20.0       # value() of a state, until measured
PLACER_BUDGET_S = 300.0
OPEN_FIT = 0.5           # v7: open-move variants start if the time left covers this share of the base's route
OPEN_MAX = om_mod.MAX_VARIANTS
# placer settings, fixed before the table: (name, --spread). State 0 is the registered one (channel 1, spread 2).
STATE0 = ("v4-spread2", 2.0)
# trials after state 0: (name, --spread, extra placer flags). "icm4" is the first place move (pcb-bq5 step 1d): routed
# at the same time as state 0 (--pair 1). spread0 and spread3 run only if neither of the two is complete.
ICM4 = ("icm4", 2.0, ("--ic-margin", "4"))
SETTINGS = [ICM4, ("spread0", 0.0, ()), ("spread3", 3.0, ())]  # 3 trials: 4 settings in all
CHANNEL = 1.0
# copy of eval.e2e.INNER_ROUTER (a test compares them)
INNER_ROUTER = {
    "name": "fr-keepout v21", "commit": "f5d8428", "eval_commit": "cce1b7c", "budget_s": 300.0, "seed": 0,
    "command": ["uv", "run", "python", "-m", "router.fr_keepout", "{input}", "{output}", "{budget_s}", "{seed}"],
}

# v6 (pcb-rk4p): opt-in `--trial-router v34`: trial routes use Router v34 (the pin since pcb-it1r); default stays v21
SWITCHES_V34 = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup",
                "--grid-legal"]
INNER_ROUTER_V34 = {
    "name": "fr-keepout v34", "commit": "3d4a87c3", "eval_commit": "ab2f80c", "budget_s": 300.0, "seed": 0,
    "command": [*INNER_ROUTER["command"], *SWITCHES_V34],
}
TRIAL_ROUTERS = {"v21": INNER_ROUTER, "v34": INNER_ROUTER_V34}


def better(a, b) -> bool:
    """a strictly better than b (tuples (shorts, unconnected, errors); None = no value)."""
    return a is not None and (b is None or tuple(a) < tuple(b))


def trial_fits(left_s: float, longest_route_s: float, value_s: float = VALUE_EST_S) -> bool:
    """A trial starts only if the time left covers the longest routing seen plus its value plus the margin."""
    return left_s >= longest_route_s + value_s + MARGIN_S


def sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def _run(cmd, cwd, limit_s: float, log: Path) -> tuple[str, float]:
    t0 = time.monotonic()
    env = {k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"}
    with open(log, "w") as f:
        p = subprocess.Popen(cmd, cwd=cwd, stdout=f, stderr=subprocess.STDOUT, start_new_session=True, env=env)
        try:
            rc = p.wait(timeout=max(limit_s, 1.0))
            st = "ok" if rc == 0 else f"exit {rc}"
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGKILL)
            p.wait()
            st = "timeout"
    return st, time.monotonic() - t0


def place_with(inp: Path, fixed: Path, out: Path, spread: float, log: Path, limit_s: float = PLACER_BUDGET_S,
               extra=()) -> bool:
    cmd = [sys.executable, "-m", "router.place.placer", str(inp), str(fixed), str(out),
           "--budget-s", f"{PLACER_BUDGET_S:g}", "--channel", f"{CHANNEL:g}", "--spread", f"{spread:g}", *extra]
    st, _ = _run(cmd, ROOT, max(1.0, min(PLACER_BUDGET_S, limit_s)), log)
    return st == "ok" and out.is_file()


def route_value(placed: Path, work: Path, limit_s: float, deadline: float, router_fn=None, value_fn=None,
                inner=None) -> dict:
    """Route `placed` with the pinned router (killed at limit_s), then value(). {"status","route_s","value","value_s"}."""
    work.mkdir(parents=True, exist_ok=True)
    routed = work / "routed.kicad_pcb"
    routed.unlink(missing_ok=True)
    if router_fn is None:
        inner = inner or INNER_ROUTER
        fill = {"input": str(placed), "output": str(routed), "budget_s": f"{inner['budget_s']:g}",
                "seed": str(inner["seed"])}
        cmd = [str(a).format(**fill) for a in inner["command"]]
        st, s = _run(cmd, ROOT, min(limit_s, inner["budget_s"]), work / "router.log")
    else:
        st, s = router_fn(placed, routed, limit_s)
    r = {"status": st, "route_s": round(s, 1), "value": None, "value_s": 0.0}
    if st != "ok" or not routed.is_file():
        return r
    t0 = time.monotonic()
    if value_fn is None:
        from router.search import loop
        (work / "val").mkdir(exist_ok=True)
        v = loop.value(routed, placed, work / "val", deadline)
        r["value"] = list(v["v"])
    else:
        r["value"] = list(value_fn(routed, placed, deadline))
    r["value_s"] = round(time.monotonic() - t0, 1)
    return r


def _copy(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)
    pro = Path(src).with_suffix(".kicad_pro")
    if pro.exists():
        shutil.copyfile(pro, Path(dst).with_suffix(".kicad_pro"))


def p0_ok(inp: Path, placed: Path, fixed: Path) -> bool:
    """P0 of a placement by eval.placement (about 0.5 s)."""
    try:
        r = subprocess.run([sys.executable, "-m", "eval.placement", str(inp), str(placed), str(fixed)], cwd=ROOT,
                           capture_output=True, text=True, timeout=120)
        return bool(json.loads(r.stdout.strip().splitlines()[-1]).get("P0_ok"))
    except Exception:
        return False


def required_value(inp: Path):
    """v4: value_fn over the designer's required joins (e9): (shorts, required joins open, counted errors) of the
    legal copper. None if the input has no required list (then the v2 value is used)."""
    from eval import connectivity
    req = connectivity.required_of(inp)
    if req is None:
        return None

    def fn(routed: Path, placed: Path, deadline: float):
        from router.search import loop
        wd = Path(routed).parent / "val4"
        wd.mkdir(exist_ok=True)
        v = loop.value(Path(routed), Path(placed), wd, deadline)
        sc = connectivity.score(req, connectivity.clusters(Path(v["legal_path"])))
        fn.legal[str(routed)] = v["legal_path"]   # joint-search-v7: the open-moves step reads the legal copper
        return (v["shorts"], sc["required_suite_nets"] - sc["made"], v["errors"])
    fn.legal = {}
    return fn


def _complete(v) -> bool:
    return v is not None and tuple(v) == (0, 0, 0)


def search(inp, fixed, out, budget_s: float, work=None, router_fn=None, value_fn=None, place_fn=None,
           pair: bool = True, p0_fn=None, copper_contact: bool = False, v4: bool = False, wide: bool = False,
           trial_router: str = "v21", open_moves: bool = False, open_fn=None,
           pin_rows: bool = False) -> dict:
    """State 0 and trial icm4: placed first, then (pair) routed at the same time, each killed at the time left.
    State 0 complete -> state 0 is returned and nothing else starts. Else the better value wins, a tie returns state 0,
    a killed or failed routing has no value. If neither is complete and time is left, spread0 and spread3 follow one
    after the other. pair=False: state 0, icm4, spread0, spread3 one after the other (comparison)."""
    t0 = time.monotonic()
    inp, fixed, out = Path(inp).resolve(), Path(fixed).resolve(), Path(out).resolve()
    wd = Path(work).resolve() if work else out.parent / (out.stem + ".ps-work")
    if wd.exists():
        shutil.rmtree(wd)
    wd.mkdir(parents=True)
    end = t0 + budget_s - MARGIN_S
    place = place_fn or place_with
    p0 = p0_fn or (lambda p: p0_ok(inp, p, fixed))
    if v4:   # joint-search-v4: value over the required joins; variants best first (spread3, spread0, icm4)
        value_fn = value_fn or required_value(inp)
    settings = [("spread3", 3.0, ()), ("spread0", 0.0, ()), ICM4] if v4 else SETTINGS
    cc = ("--copper-contact",) if copper_contact else ()   # v3: the placer switch, on every state's command

    def limit() -> float:   # kill limit of a placer call: min(300, seconds left until end), at least 1 s
        return max(1.0, min(PLACER_BUDGET_S, end - time.monotonic()))

    def rel() -> float:
        return round(time.monotonic() - t0, 1)
    log = {"router": "joint-search", "version": 4 if v4 else (3 if copper_contact else 2), "mode": "place", "pair": bool(pair),
           "copper_contact": bool(copper_contact), "budget_s": budget_s, "trials": []}
    if pin_rows:
        log["pin_rows"] = {}

    def rows(p: Path, name: str) -> None:   # pin-rows-v1: rowed copy replaces the placement only if P0 still passes
        if not pin_rows:
            return
        from router.place import pin_rows as pr_mod
        tmp = p.with_name("rowed.kicad_pcb")
        res = pr_mod.apply_rows_sub(p, tmp, fixed)
        if res.get("rowed") and tmp.exists():
            for ext in (".kicad_dru", ".kicad_pro"):
                for src in (p.with_suffix(ext), inp.with_suffix(ext)):
                    if src.exists():
                        shutil.copyfile(src, tmp.with_suffix(ext))
                        break
            if p0(tmp):
                shutil.copyfile(tmp, p)
            else:
                res["kept"] = "unrowed: P0 failed"
        log["pin_rows"][name] = res

    s0 = wd / "s0" / "placed.kicad_pcb"
    s0.parent.mkdir()
    if not place(inp, fixed, s0, STATE0[1], wd / "s0" / "placer.log", limit(), cc):
        log["error"] = "state 0 failed"
        print(json.dumps(log))
        sys.exit(3)
    rows(s0, STATE0[0])
    _copy(s0, out)           # a legal answer exists from now on
    seen = {sha(s0): STATE0[0]}
    byname = {STATE0[0]: s0}
    entries = {STATE0[0]: {"setting": STATE0[0], "sha256": sha(s0)}}
    order = [STATE0[0]]      # trials in the log, in order

    def make(name, sp, extra) -> bool:   # place a trial; False = it is not routed
        d = wd / name
        d.mkdir()
        p = d / "placed.kicad_pcb"
        e = {"setting": name}
        entries[name] = e
        order.append(name)
        if time.monotonic() > end:
            e["status"] = "no time to place"
            return False
        if not place(inp, fixed, p, sp, d / "placer.log", limit(), (*extra, *cc)):
            e["status"] = "placer failed"
            return False
        for ext in (".kicad_dru", ".kicad_pro"):   # v4: the input's rules go with the placement (P0 and the router)
            if inp.with_suffix(ext).exists() and not p.with_suffix(ext).exists():
                shutil.copyfile(inp.with_suffix(ext), p.with_suffix(ext))
        rows(p, name)
        h = sha(p)
        e["sha256"] = h
        if h in seen:
            e["status"] = "same placement as " + seen[h]
            return False
        if not p0(p):
            e["status"] = "P0 failed"
            return False
        seen[h] = name
        byname[name] = p
        return True

    best_name, best_val = STATE0[0], None
    longest, vlongest = 0.0, VALUE_EST_S

    def go(name) -> dict:   # route + value one placement (any thread)
        start = rel()
        r = route_value(byname[name], wd / name, max(1.0, end - time.monotonic()), end, router_fn, value_fn,
                        TRIAL_ROUTERS[trial_router])
        r.update(start_s=start, end_s=rel(), killed=(r["status"] == "timeout"))
        return r

    def record(name, r) -> None:
        nonlocal longest, vlongest
        longest = max(longest, r["route_s"])
        if r["value_s"]:
            vlongest = max(vlongest, r["value_s"])
        entries[name].update(status=r["status"], route_s=r["route_s"], value=r["value"], value_s=r["value_s"],
                             start_s=r["start_s"], end_s=r["end_s"], killed=r["killed"])

    def consider(name, val) -> None:   # keep a trial only if strictly better than the best so far
        nonlocal best_name, best_val
        if better(val, best_val):
            best_name, best_val = name, val
            _copy(byname[name], out)

    def open_prepare(base, r0) -> list[str]:   # v7: variants that move parts off the pads of the open connections
        left = end - time.monotonic()
        est = r0["route_s"]
        if left < OPEN_FIT * est + vlongest:   # a variant is routed like its base: needs about as long
            log["open_moves"] = {"status": "no time", "left_s": round(left, 1), "route_s": est}
            return []
        rp = str(wd / base / "routed.kicad_pcb")
        legal = getattr(value_fn, "legal", {}).get(rp, rp)
        mk = open_fn or om_mod.make_variants
        try:
            vs = mk(inp, byname[base], fixed, legal, wd, p0)
        except Exception as ex:   # a failed helper never costs the answer already chosen
            log["open_moves"] = {"status": "error", "error": repr(ex)[:200]}
            return []
        log["open_moves"] = {"status": "ok", "base": base, "left_s": round(left, 1),
                             "variants": [n for n, _ in vs]}
        names = []
        for n, pth in vs:
            e = {"setting": n, "sha256": sha(pth)}
            entries[n] = e
            order.append(n)
            if e["sha256"] in seen:
                e["status"] = "same placement as " + seen[e["sha256"]]
                continue
            seen[e["sha256"]] = n
            byname[n] = pth
            names.append(n)
        return names

    rest = list(settings)
    first = [STATE0[0]]
    if pair:
        take = len(rest) if wide else 1   # wide: every variant is placed now and routed with state 0 at the same time
        for _ in range(take):
            n, sp, ex = rest.pop(0)
            if make(n, sp, ex):
                first.append(n)
        results = {}
        extra: list[str] = []
        if len(first) == 1 and not open_moves:
            results[STATE0[0]] = go(STATE0[0])
        else:
            with ThreadPoolExecutor(len(first) + (OPEN_MAX if open_moves else 0)) as pool:
                futs = {nm: pool.submit(go, nm) for nm in first}
                if open_moves:   # variants start as soon as state 0 is routed, beside the other trials
                    r0 = futs[STATE0[0]].result()
                    if r0["value"] is not None and not _complete(r0["value"]):
                        extra = open_prepare(STATE0[0], r0)
                        futs.update({nm: pool.submit(go, nm) for nm in extra})
                results = {nm: f.result() for nm, f in futs.items()}
        for nm in first + extra:
            record(nm, results[nm])
        v0 = results[STATE0[0]]["value"]
        best_val = v0
        for nm in first[1:] + extra:
            consider(nm, results[nm]["value"])
        if wide:
            rest = []
        # a tie returns state 0: consider() keeps a trial only if strictly better than the best so far
        if _complete(v0):
            rest = []
    else:
        r0 = go(STATE0[0])
        record(STATE0[0], r0)
        best_val = r0["value"]
        if _complete(best_val):
            rest = []
    for n, sp, ex in rest:
        if _complete(best_val):
            break
        left = end - time.monotonic()
        if not trial_fits(left, longest, vlongest):
            order.append(n)
            entries[n] = {"setting": n, "status": "no time"}
            continue
        if not make(n, sp, ex):
            continue
        r = go(n)
        record(n, r)
        consider(n, r["value"])
    log["trials"] = [entries[n] for n in order]
    log.update(returned=best_name, value=best_val, seconds=round(time.monotonic() - t0, 1), out_sha=sha(out))
    return log


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("fixed")
    ap.add_argument("out")
    ap.add_argument("--budget-s", type=float, default=300.0)
    ap.add_argument("--work", default=None)
    ap.add_argument("--copper-contact", action="store_true",
                    help="v3: every state's placer command carries --copper-contact (default off = v2)")
    ap.add_argument("--pair", type=int, default=1, help="1: state 0 and icm4 routed at the same time; 0: one by one")
    ap.add_argument("--wide", action="store_true", help="v5: all variants routed at the same time as state 0 (default off)")
    ap.add_argument("--trial-router", choices=sorted(TRIAL_ROUTERS), default="v21",
                    help="v6: router for the trial routes (default v21 = the old pin)")
    ap.add_argument("--open-moves", action="store_true",
                    help="v7: after the first full route, variants that move parts off the open pads (default off)")
    ap.add_argument("--pin-rows", action="store_true",
                    help="pin-rows-v1: parts on neighbouring chip pins moved into a row after every placement (default off)")
    ap.add_argument("--v4", action="store_true", help="v4: value over required joins; variants spread3, spread0, icm4")
    a = ap.parse_args(argv)
    log = search(a.input, a.fixed, a.out, a.budget_s, a.work, pair=bool(a.pair), copper_contact=a.copper_contact,
                 v4=a.v4, wide=a.wide, trial_router=a.trial_router, open_moves=a.open_moves,
                 pin_rows=a.pin_rows)
    print(json.dumps(log))
    return 0


if __name__ == "__main__":
    sys.exit(main())
