"""Ribbon mm covered (same net+layer, within 0.02 mm) per snapshot, per arm."""
import importlib.util, math, sys, json
from pathlib import Path
R = Path(__file__).resolve().parents[1]
sp = importlib.util.spec_from_file_location("ap", R / "tools/autopsy.py")
ap = importlib.util.module_from_spec(sp)
sys.modules["ap"] = ap
sp.loader.exec_module(ap)
W = R / "runs/builder/e465/s4/work"
bb = ap.parse_board(R / "runs/builder/e465/lay.kicad_pcb")
rib = [(bb["nets"][t[6]], t[0], t[1], t[2], t[3], t[5]) for t in bb["tracks"]]
tot = sum(math.hypot(r[3] - r[1], r[4] - r[2]) for r in rib)
res = {}
for arm in ("e465", "e465mov"):
    for s in ["stages/01-import", "stages/02-legalize", "stages/03-reroute", "stages/06-fallback", "stages/07-fr-ripup", "stages/08-dangling", "routed"]:
        b = ap.parse_board(W / arm / (s + ".kicad_pcb"))
        by = {}
        for t in b["tracks"]:
            by.setdefault((b["nets"][t[6]], t[5]), []).append(t)
        cov = 0.0
        for n, x1, y1, x2, y2, ly in rib:
            L = math.hypot(x2 - x1, y2 - y1)
            k = max(1, int(L / 0.25))
            hit = 0
            for i in range(k):
                px, py = x1 + (x2 - x1) * (i + .5) / k, y1 + (y2 - y1) * (i + .5) / k
                if any(ap._pt_seg(px, py, t) <= 0.02 for t in by.get((n, ly), ())):
                    hit += 1
            cov += L * hit / k
        res["%s %s" % (arm, s)] = round(cov, 1)
print("ribbon total mm", round(tot, 1))
for k, v in res.items():
    print(k, v)
