"""E148: per-board plan choice. Runs Router v40 (arm A) and the E136 via-free plan + 15% take-back (arm B) side by side
as two fr_keepout processes, each with the same flags and the board's budget minus a scoring reserve, then keeps the
better result by (shorts, opens, DRC errors, vias) -- lexicographic, lower is better; ties go to v40.
CLI: python -m router.fr_keepout.e148_pick <input> <output> <budget_s> <seed> [fr_keepout flags...]
No board fact splits the winners (layers: PSLab 4, 120ch 2, karabas 2; pad density/size/smd share all overlap), so the
choice is made by running both. Prints one JSON line (also written to <output dir>/e148.json).
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

from eval import drc, metrics

PLAN_ARM = "L" if os.environ.get("PCB_E148_PLAN") == "e149" else "K15"  # e149 needs PCB_E149_P / PCB_E149_THR set
ARMS = {"v40": {}, "plan15": {"PCB_E136": "1", "PCB_E138_ARM": "A", "PCB_E140_ARM": PLAN_ARM}}
SEQ = os.environ.get("PCB_E148_SEQ") == "1"  # plan arm first (half of the arm budget), then v40 with all the time left
RESERVE_FRAC = 0.12  # share of the budget kept for scoring the two results
RESERVE_MIN_S, RESERVE_MAX_S = 30.0, 120.0


RULE_TYPES = ("clearance", "hole_clearance", "copper_edge_clearance", "track_width", "via_diameter", "annular_width",
              "drill_out_of_range", "hole_to_hole", "tracks_crossing", "items_not_allowed", "item_on_disabled_layer")


def key(board: Path, inp: Path) -> tuple:
    """(shorts, opens + nets touched by a clearance/track/via-rule error, errors, vias): lower is better.
    Illegal copper never counts as routed, so a net with a rule error counts as open."""
    from eval import sexpr
    r = drc.run(board, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
    bt = r["by_type"]
    shorts = bt.get("shorting_items", {}).get("error", 0)
    errs, _ = metrics._error_count(r)
    nets = metrics.item_nets(sexpr.parse_file(board))
    bad = set()
    for v in r["report"].get("violations") or []:
        if v.get("type") in RULE_TYPES and metrics._is_error(v):
            bad |= {nets.get(it.get("uuid"), "") for it in v.get("items") or []}
    bad.discard("")
    vias = board.read_text(errors="ignore").count("(via ")
    return (shorts, r["unconnected"] + len(bad), errs, vias)


def _start(name, env, w, inp, b, seed, flags):
    w.mkdir(parents=True, exist_ok=True)
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        src = inp.with_suffix(ext)
        if src.exists():
            shutil.copyfile(src, w / ("input" + ext))
    return subprocess.Popen(
        [sys.executable, "-m", "router.fr_keepout", str(w / "input.kicad_pcb"), str(w / "routed.kicad_pcb"),
         str(int(b)), seed] + flags, env=dict(os.environ, **env), stdout=open(w / "log.json", "w"),
        stderr=open(w / "err.log", "w"))


def main(a: list[str]) -> int:
    inp, out, budget, seed = Path(a[0]), Path(a[1]), float(a[2]), a[3]
    flags = a[4:]
    t0 = time.monotonic()
    reserve = min(RESERVE_MAX_S, max(RESERVE_MIN_S, RESERVE_FRAC * budget))
    b = max(10.0, budget - reserve)
    work = out.parent / "e148_arms"
    procs, used = {}, {}
    if SEQ:  # plan arm first, capped at half of the arm budget; v40 gets what is left (stops on no progress)
        ta = time.monotonic()
        p = _start("plan15", ARMS["plan15"], work / "plan15", inp, b / 2, seed, flags)
        try:
            p.wait(timeout=b / 2 * 1.15)
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
        used["plan15"] = round(time.monotonic() - ta, 1)
        left = max(10.0, budget - reserve - (time.monotonic() - t0))
        used["v40_budget"] = round(left, 1)
        tb = time.monotonic()
        p = _start("v40", ARMS["v40"], work / "v40", inp, left, seed, flags)
        p.wait()
        used["v40"] = round(time.monotonic() - tb, 1)
    else:
        for name, env in ARMS.items():
            procs[name] = _start(name, env, work / name, inp, b, seed, flags)
        for p in procs.values():
            p.wait()
    keys, best = {}, None
    for name in ARMS:  # v40 first: wins ties
        rb = work / name / "routed.kicad_pcb"
        if not rb.exists():
            continue
        try:
            keys[name] = key(rb, work / name / "input.kicad_pcb")
        except Exception as ex:  # a scoring failure must not lose the board
            keys[name] = None
            keys[name + "_err"] = repr(ex)[:200]
            continue
        if best is None or keys[name] < keys[best]:
            best = name
    if best is None:
        best = next((n for n in ARMS if (work / n / "routed.kicad_pcb").exists()), None)
    if best is not None:
        shutil.copyfile(work / best / "routed.kicad_pcb", out)
        st = work / best / "stages"
        if st.exists():
            shutil.rmtree(out.parent / "stages", ignore_errors=True)
            shutil.copytree(st, out.parent / "stages")
    info = {"router": "fr-keepout-e148", "pick": best, "keys": keys, "arm_budget_s": b, "seq": SEQ, "used": used,
            "elapsed_s": round(time.monotonic() - t0, 1)}
    (out.parent / "e148.json").write_text(json.dumps(info))
    print(json.dumps(info))
    return 0 if best else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
