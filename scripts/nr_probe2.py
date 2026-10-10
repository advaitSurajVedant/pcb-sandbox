import sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
import time
from router.place import pcb_ops, placer
b = sys.argv[1]
S = R / "data/boards/placement" / b
d = pcb_ops.dump(S / "input.kicad_pcb", S / "fixed.json")
prob = placer.Problem(d)
for mode_th in (True, False):
    for g in (0.25, 0.125):
        pl = placer.Placer(prob, g, time.time() + 60)
        if not mode_th:
            pl.th = [[[] for _ in r] for r in pl.th]
        try:
            pl.construct(0)
            print("th", mode_th, g, "ok")
        except placer.NoRoom as e:
            print("th", mode_th, g, str(e))
