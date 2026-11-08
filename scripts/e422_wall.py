"""E422: poncho GND: what the -1 cells around the two pads are. usage: /usr/bin/python3 scripts/e422_wall.py"""
import json, sys, collections
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "scripts", ROOT / "tools"):
    sys.path.insert(0, str(p))
from router.learn.viaspot import maze_finisher as MF  # noqa: E402

AUT = json.load(open(ROOT / "runs/autopsy/fr-keepout@v63-e14-c3/dev-v2-rs2/pcbench__ponchoeduciaaiot_ponchoeduciaaiot.json"))
F = MF.Finisher(sys.argv[1] if len(sys.argv) > 1 else str(ROOT / AUT["routed"]), str(ROOT / AUT["input"]))
o = AUT["list"][0]
k = F.idx["GND"]
print("rules", F.rules, "nl", F.nl, "layers", F.b["layers"])
for w in (0.5, 0.25):
    gr = F.grid(w)
    for e in (o["a"], o["b"]):
        cy, cx = gr.cell(*e)
        r = int(2.0 / gr.g)
        for L in range(F.nl):
            sub = gr.full[L][cy - r:cy + r + 1, cx - r:cx + r + 1]
            c = collections.Counter(sub.ravel().tolist())
            print("w", w, "pad", e, "layer", L, "cells", dict(c.most_common(5)), "gnd", k)
for p in F.b["pads"]:
    if abs(p[0] - o["a"][0]) < 3 and abs(p[1] - (o["a"][1] + o["b"][1]) / 2) < 5:
        print("pad", [round(v, 2) if isinstance(v, float) else v for v in p])
