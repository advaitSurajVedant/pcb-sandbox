import sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
from router.place import pcb_ops
b = sys.argv[1]
S = R / "data/boards/placement" / b
d = pcb_ops.dump(S / "input.kicad_pcb", S / "fixed.json")
for p in d["parts"]:
    bx = p["box"] if "box" in p else p["var"][0]["box"]
    w, h = bx[2] - bx[0], bx[3] - bx[1]
    print(p["ref"], "F" if p["free"] else "X", p["side"], round(w, 1), round(h, 1), len(p["th"] if "th" in p else p["var"][0]["th"]))
