"""E240: why a bus's taper is blocked. usage: e240_dbg.py <bus>"""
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
for tag in ("ends_a", "ends_b"):
    es = [tuple(w[tag][0]) for w in ws]
    c = (sum(q[0] for q in es) / n, sum(q[1] for q in es) / n)
    for d in S._leave(es, c, D, x0, y0, S.RES):
        d = np.array(d)
        nrm = np.array([-d[1], d[0]])
        order = sorted(range(n), key=lambda i: d[0] * (es[i][1] - c[1]) - d[1] * (es[i][0] - c[0]))
        for li in (0, 1):
            rep = []
            for k, i in enumerate(order):
                e = np.array(es[i])
                worst = 9.0
                where = None
                for L in (3.0, 6.0, 9.0):
                    p1 = e + d * S.ESC
                    p2 = np.array(c) + d * L + nrm * (k - (n - 1) / 2) * S.PITCH
                    for t in (0.0, 0.25, 0.5, 0.75, 1.0):
                        pt = e + (p1 - e) * t if False else None
                legs = [(e + d * 0.6, p1)]
                for (u, v) in legs:
                    for t in np.linspace(0, 1, 20):
                        x, y = u + (v - u) * t
                        dv = D[li][int(round((x - x0) / S.RES)), int(round((y - y0) / S.RES))]
                        if dv < worst:
                            worst, where = dv, (round(x, 2), round(y, 2))
                rep.append((k, round(float(worst), 2), where))
            print(tag, "dir", d.round(2), "layer", li, "ESC-leg worst room per pin (need %.2f)" % (S.W / 2 + S.CLR), rep[:4])
