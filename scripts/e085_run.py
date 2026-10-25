"""E083 step 1: run the grouped / alone finisher on stored Router v40 boards and score the result.
usage: uv run python scripts/e085_run.py <board> <arm> [run=r3] [budget=400]
Writes runs/builder/e085/<board>-<run>-<arm>/ (a scorer-shaped dir) and appends a row to runs/builder/e085/rows.jsonl.
"""
import json
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, "tools")
from eval import metrics  # noqa: E402
import autopsy as A  # noqa: E402
from router.finish import grouped_vias as G  # noqa: E402

board, arm = sys.argv[1], sys.argv[2]
run = sys.argv[3] if len(sys.argv) > 3 else "r3"
budget = float(sys.argv[4]) if len(sys.argv) > 4 else 120.0
rid = {"r1": "fr-keepout@v34-e9-r1", "r2": "fr-keepout@v34-e9-r2", "r3": "fr-keepout@v34-e9-r3"}[run]
src = Path("runs/eval") / rid / "dev-v2-rs" / board / "s0"
rs = Path("eval/suites/rs/dev-v2-rs") / board
aj = Path("runs/autopsy") / rid / "dev-v2-rs" / (board + ".json")
aj = aj if aj.exists() else None
out = Path("runs/builder/e085") / ("%s-%s-%s" % (board.replace("pcbench__", ""), run, arm))
out.mkdir(parents=True, exist_ok=True)
for f in rs.glob("input.*"):
    shutil.copy(f, out / f.name)
shutil.copy(src / "input.kicad_pcb", out / "input.kicad_pcb")
for f in ("routed.kicad_pro", "routed.kicad_dru"):
    if (src / f).exists():
        shutil.copy(src / f, out / f)
t0 = time.time()
stats = G.run(src / "routed.kicad_pcb", src / "input.kicad_pcb", out / "routed.kicad_pcb", arm, aj, budget)
o = metrics.tiers(str(out / "input.kicad_pcb"), str(out / "routed.kicad_pcb"))
d = o.get("detail", {})
res = A.autopsy(out / "routed.kicad_pcb", out / "input.kicad_pcb", crossings_budget=0.1)
row = {"board": board, "run": run, "arm": arm, "via_opens_before": stats["via_opens"], "opens_before": stats["opens"],
       "via_opens_closed": stats["closed"], "how": stats.get("how"), "opens_after": res["opens"], "classes_after": res["classes"],
       "T0": o.get("T0_integrity_ok"), "shorts": o.get("T1_shorts"), "drc_errors": o.get("T3_drc_errors"),
       "error_types": d.get("error_types"), "err": d.get("error"), "vias_added": stats["vias_added"],
       "seconds": round(time.time() - t0, 1)}
with open("runs/builder/e085/rows.jsonl", "a") as fh:
    fh.write(json.dumps(row, default=str) + "\n")
print(json.dumps(row, default=str)[:700])
