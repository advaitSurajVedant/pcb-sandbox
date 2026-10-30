import json, math, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "router"))
p = json.load(open(ROOT / "runs/builder/e237/plan/plan.json"))
from router.core import plan as P
A = P._autopsy()
d = P.load_designer(A, ROOT / "runs/fixtures/P8000_WDC_Emulator_P8000_WDC_Emulator/raw.kicad_pcb", ROOT / "runs/builder/e236/tmp")
print(d.keys(), len(d["tracks"]), len(d["vias"]))
n = 0
for b in p["bundles"]:
    if b["plan"] is None and n < 6:
        n += 1
        net = b["nets"][0]; pa = b["ends_a"][0]; pb = b["ends_b"][0]
        ts = [t for t in d["tracks"] if d["nets"][t[6]] == net]
        ends = [(t[0], t[1]) for t in ts] + [(t[2], t[3]) for t in ts]
        da = min((math.hypot(e[0]-pa[0], e[1]-pa[1]) for e in ends), default=None)
        db = min((math.hypot(e[0]-pb[0], e[1]-pb[1]) for e in ends), default=None)
        print(net, len(ts), pa, pb, da, db)
print("arcs", len(d["arcs"]), d["arcs"][:1], d["tracks"][0], d["vias"][0])
net = "/PA0"
ts = [t for t in d["tracks"] if d["nets"][t[6]] == net]
ar = [t for t in d["arcs"] if d["nets"][t[-1]] == net] if d["arcs"] else []
print(len(ar))
for t in ts: print([round(x,2) if isinstance(x,float) else x for x in t])
print([v for v in d["vias"] if d["nets"][v[4]] == net])
print(d["pads"][0], [p for p in d["pads"] if d["nets"][p[7]]==net][:3])
