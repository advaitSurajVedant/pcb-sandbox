"""E084 step 2 (b): finisher --arm alone with plain|learned via spots on stored v40 runs.
usage: uv run python scripts/e084_run.py <board-short> <run r1|r2|r3> <plain|learned> [budget=500]"""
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

short, run, site = sys.argv[1:4]
budget = float(sys.argv[4]) if len(sys.argv) > 4 else 500.0
board = "pcbench__" + short
src = Path("runs/eval/fr-keepout@v40-e11-%s/dev-v2-rs2/%s/s0" % (run, board))
out = Path("runs/builder/e084/b/%s-%s-%s" % (short, run, site))
out.mkdir(parents=True, exist_ok=True)
for f in ("input.kicad_pcb", "input.kicad_pro", "input.kicad_dru", "routed.kicad_pro", "routed.kicad_dru"):
    if (src / f).exists():
        shutil.copy(src / f, out / f)
for f in Path("eval/suites/rs/dev-v2-rs2/" + board).glob("input.*"):
    if f.name != "input.kicad_pcb":
        shutil.copy(f, out / f.name)
import os  # noqa: E402
os.environ["PCB_VIA_CACHE"] = "runs/builder/e084/b/cache/%s.pkl" % short
t0 = time.time()
st = G.run(src / "routed.kicad_pcb", src / "input.kicad_pcb", out / "routed.kicad_pcb", "alone", None, budget, site,
           log=lambda *a: None)
sec = round(time.time() - t0, 1)
o = metrics.tiers(str(out / "input.kicad_pcb"), str(out / "routed.kicad_pcb"))
res = A.autopsy(out / "routed.kicad_pcb", out / "input.kicad_pcb", crossings_budget=0.1)
lv = res.get("live") or {}
row = {"board": short, "run": run, "site": site, "via_before": st["via_opens"], "closed": st["closed"],
       "opens_after": res["opens"], "shorts": o.get("T1_shorts"), "drc": o.get("T3_drc_errors"),
       "vias_added": st["vias_added"], "sec": sec, "err": str((o.get("detail") or {}).get("error"))[:200], "partial": lv.get("score")}
with open("runs/builder/e084/b/rows.jsonl", "a") as fh:
    fh.write(json.dumps(row, default=str) + "\n")
print(json.dumps(row, default=str))
