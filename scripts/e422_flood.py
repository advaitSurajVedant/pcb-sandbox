"""E422: per open end, the connected free/own area on the pad's layer(s) (no vias) in the finisher grid at the net's width: size (mm2) and what borders it.
usage: /usr/bin/python3 scripts/e422_flood.py <short> [board] -> runs/builder/e422/flood_<short>[_nz].json"""
import json, sys, collections
from pathlib import Path
import numpy as np
from scipy import ndimage
ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "scripts", ROOT / "tools"):
    sys.path.insert(0, str(p))
from router.learn.viaspot import maze_finisher as MF  # noqa: E402

BOARDS = {"nunchuk": ("nunchuk_rf_hw_NunchukRF_V3", ["NRF_MOSI"]), "poncho": ("ponchoeduciaaiot_ponchoeduciaaiot", ["GND"]),
          "pslab": ("kitspace_PSLab", ["MICout", "AN4", "SDA", "SCL"])}
short = sys.argv[1]
name, nets = BOARDS[short]
AUT = json.load(open(ROOT / ("runs/autopsy/fr-keepout@v63-e14-c3/dev-v2-rs2/pcbench__%s.json" % name)))
brd = sys.argv[2] if len(sys.argv) > 2 else str(ROOT / AUT["routed"])
F = MF.Finisher(brd, str(ROOT / AUT["input"]))
names = {v: k for k, v in F.idx.items()}
out = {}
for o in AUT["list"]:
    if o["net"] not in nets:
        continue
    k = F.idx[o["net"]]
    w_ = round(o["width"], 4)
    if len(sys.argv) > 3:   # finer grid / clearance test: pitch in mm [, clearance mm]
        clr_ = float(sys.argv[4]) if len(sys.argv) > 4 else F.rules["clearance"]
        F.grids[w_] = F.A.Grid(F.b, clr_, w_, max(F.rules["via"], F.vsize), F.rules["edge_clearance"], pitch=float(sys.argv[3]))
    gr = F.grid(w_)
    rows = []
    for e in (o["a"], o["b"]):
        pd = F.A._pad_at(F.pads_of.get(k, ()), *e)
        for L in range(F.nl):
            if not pd[6] & (1 << L):
                continue
            ok = (gr.full[L] == 0) | (gr.full[L] == k)
            lab, n = ndimage.label(ok)
            cy, cx = gr.cell(pd[0], pd[1])
            r = int(0.8 / gr.g)
            sub = lab[max(cy - r, 0):cy + r + 1, max(cx - r, 0):cx + r + 1]
            ids = [i for i in np.unique(sub) if i]
            best = max(ids, key=lambda i: int((lab == i).sum()), default=0)
            comp = lab == best if best else np.zeros_like(ok)
            area = float(comp.sum()) * gr.g ** 2
            ring = ndimage.binary_dilation(comp, iterations=2) & ~comp
            c = collections.Counter(gr.full[L][ring].tolist())
            border = {("multi/edge" if v == -1 else names.get(v, v)): round(n_ / max(ring.sum(), 1), 2) for v, n_ in c.most_common(3)}
            rows.append({"end": e, "layer": F.b["layers"][L], "area_mm2": round(area, 2), "border": border})
    out[o["net"]] = rows
    print(o["net"], [(r["layer"], r["area_mm2"], r["border"]) for r in rows])
json.dump(out, open(ROOT / ("runs/builder/e422/flood_%s%s%s.json" % (short, "_nz" if len(sys.argv) > 2 and "nz_" in sys.argv[2] else "", "_p" + sys.argv[3] if len(sys.argv) > 3 else "")), "w"), indent=1)
