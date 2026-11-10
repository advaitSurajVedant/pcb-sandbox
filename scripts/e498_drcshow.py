"""print a few DRC violations of a plan seed board: python3 scripts/e498_drcshow.py D|R [type]"""
import json, sys
from pathlib import Path
P = Path(__file__).resolve().parents[1] / "runs/builder/e498/plan"
d = json.load(open(P / ("drc_%s_seed.json" % sys.argv[1])))
want = sys.argv[2] if len(sys.argv) > 2 else None
k = 0
for v in d["violations"]:
    if want and v["type"] != want:
        continue
    print(v["type"], v["description"][:90], [(i["description"][:50], round(i["pos"]["x"], 2), round(i["pos"]["y"], 2)) for i in v["items"]])
    k += 1
    if k >= 6:
        break
