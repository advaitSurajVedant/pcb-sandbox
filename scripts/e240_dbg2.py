"""E240: where a bus's taper diagonal first hits something. usage: e240_dbg2.py <bus> <ends_a|ends_b>"""
import json
import math
import sys

import numpy as np

sys.path.insert(0, ".")
from router.core import spine as S  # noqa: E402
from router.core import plan as P  # noqa: E402

A = P._autopsy()
b = A.parse_board("runs/builder/e240S/plain_input.kicad_pcb")
bd = json.load(open("runs/builder/e238x/plan/plan.json"))["bundles"]
x0, y0, x1, y1 = b["bbox"]
nx, ny = int(math.ceil((x1 - x0) / S.RES)) + 1, int(math.ceil((y1 - y0) / S.RES)) + 1
ws = [w for w in bd if w["bundle"] == int(sys.argv[1])]
n = len(ws)
own = {w["nets"][0] for w in ws}
D = S.dist_fields(b, own, x0, y0, nx, ny)
hw = (n - 1) * S.PITCH / 2 + S.W / 2
tag = sys.argv[2]
es = [tuple(w[tag][0]) for w in ws]
c = (sum(q[0] for q in es) / n, sum(q[1] for q in es) / n)
spread = max(math.dist(e, c) for e in es)
for d in S._leave(es, c, D, x0, y0, S.RES):
    d = np.array(d)
    nrm = np.array([-d[1], d[0]])
    order = sorted(range(n), key=lambda i: d[0] * (es[i][1] - c[1]) - d[1] * (es[i][0] - c[0]))
    for fx in (1.0, 2.6, 5.0):
        L = S.ESC + max(spread - hw + S.W / 2, 0) * fx + 0.3
        for li in (0, 1):
            out = []
            for k, i in enumerate(order):
                e = np.array(es[i])
                p1 = e + d * S.ESC
                p2 = np.array(c) + d * L + nrm * (k - (n - 1) / 2) * S.PITCH
                bad = None
                for t in np.linspace(0, 1, 60):
                    x, y = p1 + (p2 - p1) * t
                    if D[li][int(round((x - x0) / S.RES)), int(round((y - y0) / S.RES))] < S.W / 2 + S.CLR - 0.01:
                        bad = (round(x, 1), round(y, 1))
                        break
                out.append(bad)
            print(tag, d.round(1), "fx", fx, "L", round(L, 1), "layer", li, out)
