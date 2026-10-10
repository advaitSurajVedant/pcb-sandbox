import sys
import time
from pathlib import Path
R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
from router.place import pcb_ops, placer
S = R / "data/boards/placement" / sys.argv[1]
d = pcb_ops.dump(S / "input.kicad_pcb", S / "fixed.json")
for p in d["parts"]:
    if "th" in p:
        p["th"] = []
    for v in p.get("var", []):
        v["th"] = []
prob = placer.Problem(d)
for mode in range(3):
    pl = placer.Placer(prob, 0.25, time.time() + 60)
    try:
        pl.construct(mode)
        print("mode", mode, "ok")
    except placer.NoRoom as e:
        print("mode", mode, e)
