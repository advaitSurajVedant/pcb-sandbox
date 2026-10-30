"""E239: why a bus has no spine: free-ness of its start and goal cells. usage: e239_dbg.py <bus number>"""
import json
import math
import sys

sys.path.insert(0, ".")
from router.core import spine as S  # noqa: E402
from router.core import plan as P  # noqa: E402

A = P._autopsy()
b = A.parse_board("runs/builder/e239S/plain_input.kicad_pcb")
bd = json.load(open("runs/builder/e238x/plan/plan.json"))["bundles"]
x0, y0, x1, y1 = b["bbox"]
nx, ny = int(math.ceil((x1 - x0) / S.RES)) + 1, int(math.ceil((y1 - y0) / S.RES)) + 1
ws = [w for w in bd if w["bundle"] == int(sys.argv[1])]
own = {w["nets"][0] for w in ws}
D = S.dist_fields(b, own, x0, y0, nx, ny)
for tag in ("ends_a", "ends_b"):
    e = [w[tag][0] for w in ws]
    c = (sum(q[0] for q in e) / len(e), sum(q[1] for q in e) / len(e))
    d = S._leave(e, c, D, x0, y0, S.RES)
    for r in (0, 1.5, 3.0):
        p = (c[0] + d[0] * r, c[1] + d[1] * r)
        i, j = int(round((p[0] - x0) / S.RES)), int(round((p[1] - y0) / S.RES))
        print(tag, r, [round(p[0], 1), round(p[1], 1)], "dir", [round(v, 2) for v in d], "D", round(D[0][i, j], 2), round(D[1][i, j], 2))
