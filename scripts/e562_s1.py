"""E562 s1: for each via-cause open in v72 t1-t3 (Aleste), is there a legal via spot (grid 1mm, room() by routed-board rules)
with a clear leg on each layer (other-net copper inflated; grid 0.2mm)? Offline."""
import importlib.util, json, math, sys
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parent.parent
RES = 0.2


def load(n, p):
    s = importlib.util.spec_from_file_location(n, ROOT / p)
    m = importlib.util.module_from_spec(s)
    sys.modules[n] = m
    s.loader.exec_module(m)
    return m


E = load("e539", "scripts/e539_diag.py")
A = E.A
src = (ROOT / "scripts/e540_reach.py").read_text().split("def main")[0]
ns = {"__file__": str(ROOT / "scripts/e540_reach.py")}
exec(compile(src, "e540", "exec"), ns)
ns["R"] = RES
raster = ns["raster"]
OUT = ROOT / "runs/builder/e562"
rows = []
for k in (1, 2, 3):
    pre = ROOT / f"runs/autopsy/fr-keepout@v72-e14-t{k}/dev-v2-rs2/pcbench__Aleste-520EX_aleste.json"
    d = json.load(open(pre))
    b = A.parse_board(ROOT / d["routed"])
    clr, vs = d["rules"]["clearance"], d["rules"]["via"]
    for o in [o for o in d["list"] if o["class"] == "via"]:
        net, a, c = o["net"], o["a"], o["b"]
        x0 = min(a[0], c[0]) - 10
        y0 = min(a[1], c[1]) - 10
        W = int((abs(a[0] - c[0]) + 20) / RES)
        H = int((abs(a[1] - c[1]) + 20) / RES)
        trk = [t[4] for t in b["tracks"] if b["nets"][t[6]] == net]
        wid = max(trk) if trk else 0.2
        lab = []
        for L in (0, 1):
            g = raster(b, net, L, x0, y0, W, H, clr + wid / 2)
            for pt in (a, c):
                i, j = int((pt[0] - x0) / RES), int((pt[1] - y0) / RES)
                g[max(j - 4, 0):j + 5, max(i - 4, 0):i + 5] = False
            lab.append(ndi.label(~g)[0])

        def at(l, p):
            return l[int((p[1] - y0) / RES), int((p[0] - x0) / RES)]

        legal = clear = 0
        ln = max(math.hypot(c[0] - a[0], c[1] - a[1]), 1e-6)
        n = int(ln / 1.0) + 1
        seen = set()
        for i in range(n + 1):
            cx = a[0] + (c[0] - a[0]) * i / n
            cy = a[1] + (c[1] - a[1]) * i / n
            for dx in np.arange(-8, 8.1, 1.0):
                for dy in np.arange(-8, 8.1, 1.0):
                    s = (round(cx + dx), round(cy + dy))
                    if s in seen:
                        continue
                    seen.add(s)
                    if not E.room(b, s[0], s[1], net, vs, clr)[0]:
                        continue
                    legal += 1
                    for L in (0, 1):
                        O = 1 - L
                        try:
                            if (at(lab[L], a) and at(lab[L], a) == at(lab[L], s) and at(lab[O], c) and at(lab[O], c) == at(lab[O], s)) or \
                               (at(lab[L], c) and at(lab[L], c) == at(lab[L], s) and at(lab[O], a) and at(lab[O], a) == at(lab[O], s)):
                                clear += 1
                                break
                        except IndexError:
                            pass
        rows.append({"run": k, "net": net, "a": a, "b": c, "legal_spots": legal, "clear_2leg": clear})
        print(k, net, legal, clear, flush=True)
json.dump(rows, open(OUT / "s1.json", "w"), indent=1)
