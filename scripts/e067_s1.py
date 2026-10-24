"""/usr/bin/python3 scripts/e066_s3.py <run> <budget_s> [graded]: finish Horticulture run N, then score it."""
import glob
import os
os.environ.setdefault('BUNDLE_CHAIN', '2'); os.environ.setdefault('BUNDLE_VIAS', '1')
import json
import shutil
import sys

sys.path.insert(0, ".")
from pathlib import Path  # noqa: E402


run = int(sys.argv[1])
budget = float(sys.argv[2])
graded = len(sys.argv) > 3
d = glob.glob(f"runs/eval/fr-keepout@v40-e11-r{run}/dev-v2-rs2/pcbench__Horticulture*/s0")[0]
d = Path(d)
src = d / "routed.kicad_pcb"
out = Path(f"runs/builder/e067/s1_r{run}")
out.mkdir(parents=True, exist_ok=True)
dst = out / "routed.kicad_pcb"
f = open("runs/builder/e067/moves.jsonl", "a")


def log(x):
    f.write(json.dumps(dict(board="Horticulture", run=run, step=1, **x)) + "\n")
    f.flush()


tries = tuple((s / 100, g) for s in range(5, 55, 5) for g in (1, -1)) if graded else ((0.25, 1), (0.25, -1), (0.5, 1), (0.5, -1))
from router.bundle_finish.finish import finish  # noqa: E402
res = finish(src, dst, budget, log, tries=tries)
res["drc_before"] = sum(res["drc_before"].values())
res["drc_after"] = sum(res["drc_after"].values()) if isinstance(res.get("drc_after"), dict) else res.get("drc_after")
print(json.dumps(res))
inp = d / "input.kicad_pcb"
for ext in (".kicad_pro", ".kicad_dru"):
    shutil.copyfile(inp.with_suffix(ext), dst.with_suffix(ext))
for n in glob.glob(str(inp.parent / "*.necks.json")) + glob.glob(str(inp.with_suffix("")) + "*.necks.json"):
    shutil.copyfile(n, out / ("routed" + Path(n).name[len("input"):] if Path(n).name.startswith("input") else Path(n).name))
