import json
from pathlib import Path
R = Path(__file__).resolve().parents[1] / "runs/builder/e418"
for w in (0, 1, 2):
    p = R / ("lift_w%d.json" % w)
    if not p.exists():
        print(w, "missing")
        continue
    for r in json.load(open(p)):
        print(w, r["net"], r["r"], r.get("lifted_items"), r.get("stuck_laid"),
              "%s/%s" % (r.get("relay_laid"), r.get("relay_total")), r.get("kicad_missing"),
              r.get("dangling"), r.get("new_drc"), r.get("error"))
