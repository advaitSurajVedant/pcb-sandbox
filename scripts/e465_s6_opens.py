"""Open connections per net for the three arms; how many sit on ribbon nets (the 98 lay segments' nets)."""
import importlib.util, sys, collections
from pathlib import Path
R = Path(__file__).resolve().parents[1]
sp = importlib.util.spec_from_file_location("ap", R / "tools/autopsy.py")
ap = importlib.util.module_from_spec(sp)
sys.modules["ap"] = ap
sp.loader.exec_module(ap)
W = R / "runs/builder/e465/s4/work"
lay = ap.parse_board(R / "runs/builder/e465/lay.kicad_pcb")
rnets = {lay["nets"][t[6]] for t in lay["tracks"]}
print("ribbon nets", len(rnets))
for arm in ("plain", "e465", "e465mov"):
    b = ap.parse_board(W / arm / "routed.kicad_pcb")
    o = ap.ratsnest(b, max_pads=5000)
    c = collections.Counter(b["nets"][x[4]] for x in o)
    on = sum(v for k, v in c.items() if k in rnets)
    print(arm, "opens", len(o), "on ribbon nets", on, "off", len(o) - on, "off nets", sorted(k for k in c if k not in rnets)[:12])
