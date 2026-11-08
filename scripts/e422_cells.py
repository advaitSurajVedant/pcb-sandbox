"""E422: per open end pad, grid start cells the finisher finds (radius 3 cells) vs free/own cells anywhere on the pad, and what blocks the pad centre.
usage: /usr/bin/python3 scripts/e422_cells.py <short> -> runs/builder/e422/cells_<short>.json"""
import json, sys, math
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "scripts", ROOT / "tools"):
    sys.path.insert(0, str(p))
from router.learn.viaspot import maze_finisher as MF  # noqa: E402

BOARDS = {"nunchuk": ("nunchuk_rf_hw_NunchukRF_V3", ["NRF_MOSI"]), "poncho": ("ponchoeduciaaiot_ponchoeduciaaiot", ["GND"]),
          "pslab": ("kitspace_PSLab", ["MICout", "AN4", "SDA", "SCL"])}
short = sys.argv[1]
name, nets = BOARDS[short]
AUT = json.load(open(ROOT / ("runs/autopsy/fr-keepout@v63-e14-c3/dev-v2-rs2/pcbench__%s.json" % name)))
F = MF.Finisher(str(ROOT / AUT["routed"]), str(ROOT / AUT["input"]))
names = {v: k for k, v in F.idx.items()}
out = {}
for o in AUT["list"]:
    if o["net"] not in nets:
        continue
    k = F.idx[o["net"]]
    gr = F.grid(round(max(o["width"], 0.0), 4))
    rows = []
    for e in (o["a"], o["b"]):
        pd = F.A._pad_at(F.pads_of.get(k, ()), *e)
        start = F._cells(gr, pd, k)
        cy, cx = gr.cell(pd[0], pd[1])
        centre = {}
        for L in range(F.nl):
            if pd[6] & (1 << L):
                v = int(gr.full[L][cy, cx])
                centre[L] = "free" if v == 0 else ("own" if v == k else names.get(v, "code%d" % v))
        # free/own cells within 1.2 mm of the pad centre, any pad layer
        r = int(1.2 / gr.g)
        found = 0
        far = None
        for L in range(F.nl):
            if not pd[6] & (1 << L):
                continue
            sub = gr.full[L][max(cy - r, 0):cy + r + 1, max(cx - r, 0):cx + r + 1]
            ok = (sub == 0) | (sub == k)
            found += int(ok.sum())
        rows.append({"pad": [round(pd[0], 3), round(pd[1], 3)], "start_cells": len(start), "centre_cell": centre,
                     "free_or_own_cells_1.2mm": found, "g": round(gr.g, 3)})
    out[o["net"]] = rows
json.dump(out, open(ROOT / ("runs/builder/e422/cells_%s.json" % short), "w"), indent=1)
for n, rows in out.items():
    for r in rows:
        print(n, r)
