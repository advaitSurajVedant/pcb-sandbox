import sys; sys.path.insert(0, ".")
from pathlib import Path
from router import e599_pipeline_launch as M
for b, s in (("NavigationThing_NavigationThing", "BV-state0"), ("clock_cb2", "BV-spread0")):
    a = Path("runs/e599/arms") / b / s / "placed.kicad_pcb"
    r = M.REC / b / "REPAIRED-rep1" / "placed.kicad_pcb"
    print(b, sorted(M.moved(a, r)))
