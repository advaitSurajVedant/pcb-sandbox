import json
import sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
from router.place import pcb_ops
b = sys.argv[1]
d = pcb_ops.dump(R / "data/boards/placement" / b / "input.kicad_pcb", R / "data/boards/placement" / b / "fixed.json")
print("clr", d["clr"], "area", [(min(p[0] for p in r), min(p[1] for p in r), max(p[0] for p in r), max(p[1] for p in r)) for r in d["area"]])
for p in d["parts"]:
    if p["ref"] == sys.argv[2]:
        for v in p["var"]:
            print(v["src"], [round(x, 2) for x in v["box"]], len(v["th"]), [[round(x, 2) for x in t] for t in v["th"][:6]])
