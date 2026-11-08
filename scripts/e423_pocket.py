"""E423: pocket (mm2) at each end pad: board-wide grid vs near-pad pair-gap grid. usage: python3 scripts/e423_pocket.py <poncho|pslab>"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "scripts", ROOT / "tools"):
    sys.path.insert(0, str(p))
import numpy as np
from scipy import ndimage
from router.finish.near_pad import NearFinisher
B = {"poncho": ("ponchoeduciaaiot_ponchoeduciaaiot", ["GND"]), "pslab": ("kitspace_PSLab", ["MICout", "SDA", "SCL"])}
name, nets = B[sys.argv[1]]
AUT = json.load(open(ROOT / ("runs/autopsy/fr-keepout@v63-e14-c3/dev-v2-rs2/pcbench__%s.json" % name)))
F = NearFinisher(str(ROOT / AUT["routed"]), str(ROOT / AUT["input"]))
print("floor", F.floor, "mask", F.mask, "rules clr", F.rules["clearance"])
out = {}
for o in AUT["list"]:
    if o["net"] not in nets:
        continue
    k = F.idx[o["net"]]
    C, big = F.combined(o)
    rows = []
    for e in (o["a"], o["b"]):
        pd = F.A._pad_at(F.pads_of[k], *e)
        res = {"end": e}
        for tag, gr in (("before", big), ("after", C)):
            best = 0
            for L in range(F.nl):
                if not pd[6] & (1 << L):
                    continue
                ok = (gr.full[L] == 0) | (gr.full[L] == k)
                lab, n = ndimage.label(ok)
                cy, cx = gr.cell(pd[0], pd[1])
                r = int(0.8 / gr.g)
                sub = lab[max(cy - r, 0):cy + r + 1, max(cx - r, 0):cx + r + 1]
                ids = [i for i in np.unique(sub) if i]
                a = max([float((lab == i).sum()) * gr.g ** 2 for i in ids], default=0)
                best = max(best, a)
            res[tag] = round(best, 2)
        rows.append(res)
    out[o["net"]] = rows
    print(o["net"], rows, flush=True)
json.dump(out, open(ROOT / ("runs/builder/e423/pocket_%s.json" % sys.argv[1]), "w"), indent=1)
