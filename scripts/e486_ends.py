import json, math, sys
from collections import Counter
from pathlib import Path
import importlib.util
ROOT = Path("/home/advait/pcb-sandbox"); sys.path.insert(0, str(ROOT)); sys.argv = [sys.argv[0]]
sp = importlib.util.spec_from_file_location("e485l", ROOT / "router/e485_launch.py")
L = importlib.util.module_from_spec(sp); sp.loader.exec_module(L)
KK = L.KK
d2 = lambda a, b, c, e: math.hypot(a - c, b - e)
for arm in "BC":
    d = ROOT / "runs/builder/e485" / arm / "stages"
    bb = L.ap().parse_board(d / "07-fr-ripup.kicad_pcb"); nets = bb["nets"]
    segs = [t for t in bb["tracks"] if nets[t[6]] in KK]
    vias = [v for v in bb["vias"] if nets[v[4]] in KK]
    pads = bb.get("pads", [])
    pts = Counter()
    rk = lambda x, y: (round(x, 2), round(y, 2))
    for t in segs:
        pts[rk(t[0], t[1])] += 1; pts[rk(t[2], t[3])] += 1
    for v in vias:
        pts[rk(v[0], v[1])] += 1
    ends = [p for p, c in pts.items() if c == 1]
    after = L.ap().parse_board(d / "08-dangling.kicad_pcb")
    kept = {(rk(t[0], t[1]), rk(t[2], t[3])) for t in after["tracks"] if after["nets"][t[6]] in KK}
    gone = [t for t in segs if (rk(t[0], t[1]), rk(t[2], t[3])) not in kept]
    ge = sum((pts[rk(t[0], t[1])] == 1) + (pts[rk(t[2], t[3])] == 1) for t in gone)
    print(arm, "segs", len(segs), "vias", len(vias), "degree-1 points", len(ends), "gone segs", len(gone), "gone with a free end", sum(1 for t in gone if pts[rk(t[0], t[1])] == 1 or pts[rk(t[2], t[3])] == 1))
