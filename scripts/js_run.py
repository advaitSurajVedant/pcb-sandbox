"""Run router.search on one board on CPUs 8-15,24-31 (children inherit the affinity).

usage: python3 scripts/js_run.py <board_dir_name> <outdir> [budget_s] [rip_k] [state0|-] [state0_s] [rip_rule]
Writes <outdir>/out.kicad_pcb, info.json, out.moves.jsonl; prints one summary line.
"""
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, os.getcwd())
os.sched_setaffinity(0, set(range(8, 16)) | set(range(24, 32)))

from router.search.loop import search  # noqa: E402

name, outdir = sys.argv[1], Path(sys.argv[2])
budget = float(sys.argv[3]) if len(sys.argv) > 3 else 300.0
rip_k = int(sys.argv[4]) if len(sys.argv) > 4 else 1
state0 = sys.argv[5] if len(sys.argv) > 5 and sys.argv[5] != '-' else None
state0_s = float(sys.argv[6]) if len(sys.argv) > 6 else 0.0
rule = sys.argv[7] if len(sys.argv) > 7 else None
outdir.mkdir(parents=True, exist_ok=True)
t0, t_start = time.monotonic(), time.strftime("%T")
info = search(Path("data/boards") / name / "input.kicad_pcb", outdir / "out.kicad_pcb", budget, 0, rip_k, state0, state0_s, rule)
info["wall_s"] = round(time.monotonic() - t0, 1)
info["started"], info["ended"] = t_start, time.strftime("%T")
(outdir / "info.json").write_text(json.dumps(info) + "\n")
print(json.dumps({k: info.get(k) for k in ("started", "ended", "wall_s", "state0_s", "state0_value", "moves",
                                           "kept_moves", "final_unconnected", "final_is_state0", "sets_planned")}))
