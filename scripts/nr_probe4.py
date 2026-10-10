import sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
from router.place import pcb_ops
S = R / "data/boards/placement" / sys.argv[1]
d = pcb_ops.dump(S / "input.kicad_pcb", S / "fixed.json")
for p in d["parts"]:
    if p["ref"] in sys.argv[2:]:
        print(p["ref"], p["side"], p["src"], [round(x, 2) for x in p["box"]], [[round(x, 2) for x in t] for t in p["th"][:3]])
