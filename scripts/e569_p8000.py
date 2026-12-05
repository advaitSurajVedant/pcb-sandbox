"""E569 (c): can the grid finisher lay P8000 VCC (1.0 mm) on the v73 t1 board? No board written.
usage: /usr/bin/python3 scripts/e569_p8000.py"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "scripts", ROOT / "tools"):
    sys.path.insert(0, str(p))
from router.learn.viaspot import maze_finisher as MF  # noqa: E402

d = ROOT / "runs/autopsy/fr-keepout@v73-e14-t1/dev-v2-rs2"
f = [x for x in d.glob("*.json") if "P8000" in x.name][0]
A = json.load(open(f))
F = MF.Finisher(str(ROOT / A["routed"]), str(ROOT / A["input"]))
o = A["list"][0]
print("open", o["net"], o["width"], "finisher clr", F.rules["clearance"])
for w in (o["width"], 0.5, 0.25):
    o2 = dict(o, width=w)
    r = F.lay(o2)
    print("width", w, "path" if r else "none", (len(r) if r else 0))
print("MARGINS", MF.MARGINS, "stages", [s.get("stage") for s in A.get("stages", [])][:12] if isinstance(A.get("stages"), list) else A.get("stages"))
