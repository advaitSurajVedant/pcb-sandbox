"""E422: PSLab: what the cells within 1.5 mm of each open end are, per layer, at the net's width. usage: /usr/bin/python3 scripts/e422_wall2.py -> runs/builder/e422/wall2.json"""
import json, sys, collections
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "scripts", ROOT / "tools"):
    sys.path.insert(0, str(p))
from router.learn.viaspot import maze_finisher as MF  # noqa: E402

AUT = json.load(open(ROOT / "runs/autopsy/fr-keepout@v63-e14-c3/dev-v2-rs2/pcbench__kitspace_PSLab.json"))
F = MF.Finisher(str(ROOT / AUT["routed"]), str(ROOT / AUT["input"]))
names = {v: k for k, v in F.idx.items()}
res = {}
gr = F.grid(0.305)
for o in AUT["list"]:
    if o["net"] not in ("MICout", "AN4", "SDA", "SCL"):
        continue
    k = F.idx[o["net"]]
    for e in (o["a"], o["b"]):
        cy, cx = gr.cell(*e)
        r = int(1.5 / gr.g)
        row = {}
        for L in range(F.nl):
            sub = gr.full[L][cy - r:cy + r + 1, cx - r:cx + r + 1]
            c = collections.Counter(sub.ravel().tolist())
            n = sub.size
            row[F.b["layers"][L]] = {("free" if v == 0 else "own" if v == k else "multi" if v == -1 else names.get(v, v)): round(c_ / n, 2)
                                     for v, c_ in c.most_common(4)}
        res[o["net"] + "@" + str(e)] = row
json.dump(res, open(ROOT / "runs/builder/e422/wall2.json", "w"), indent=1)
for k_, v in res.items():
    print(k_, {l: dict(list(d.items())[:3]) for l, d in v.items()})
