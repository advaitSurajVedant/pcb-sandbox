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

ARMS = {"v40": {}, "plan15": {"PCB_E136": "1", "PCB_E138_ARM": "A", "PCB_E140_ARM": "K15"}}
RESERVE_FRAC = 0.12  # share of the budget kept for scoring the two results
RESERVE_MIN_S, RESERVE_MAX_S = 30.0, 120.0


def key(board: Path, inp: Path) -> tuple:
    """(shorts, opens, drc errors, vias): lower is better."""
    r = drc.run(board, rules_from=inp, severity_overrides=metrics.POLICY)
    bt = r["by_type"]
    shorts = bt.get("shorting_items", {}).get("error", 0)
    errs, _ = metrics._error_count(r)
    vias = board.read_text(errors="ignore").count("(via ")
    return (shorts, r["unconnected"], errs, vias)


def main(a: list[str]) -> int:
    inp, out, budget, seed = Path(a[0]), Path(a[1]), float(a[2]), a[3]
    flags = a[4:]
    t0 = time.monotonic()
    reserve = min(RESERVE_MAX_S, max(RESERVE_MIN_S, RESERVE_FRAC * budget))
    b = max(10.0, budget - reserve)
    work = out.parent / "e148_arms"
    procs = {}
    for name, env in ARMS.items():
        w = work / name
        w.mkdir(parents=True, exist_ok=True)
        for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
            src = inp.with_suffix(ext)
            if src.exists():
                shutil.copyfile(src, w / ("input" + ext))
        e = dict(os.environ, **env)
        procs[name] = subprocess.Popen(
            [sys.executable, "-m", "router.fr_keepout", str(w / "input.kicad_pcb"), str(w / "routed.kicad_pcb"),
             str(int(b)), seed] + flags, env=e, stdout=open(w / "log.json", "w"), stderr=open(w / "err.log", "w"))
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
    info = {"router": "fr-keepout-e148", "pick": best, "keys": keys, "arm_budget_s": b,
            "elapsed_s": round(time.monotonic() - t0, 1)}
    (out.parent / "e148.json").write_text(json.dumps(info))
    print(json.dumps(info))
    return 0 if best else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
