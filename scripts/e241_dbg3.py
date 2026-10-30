"""E241 debug: legs of bus 0 end A or B, one out direction / Le / shift / layer, with an ASCII map of the field and the legs that were found"""
import sys, json, math
from pathlib import Path
import numpy as np
sys.path.insert(0, ".")
from router.core import spine as S, plan as P
A = P._autopsy()
b = A.parse_board(Path("runs/builder/e241E/plain_input.kicad_pcb"))
src = json.loads(Path("runs/builder/e238x/plan/plan.json").read_text())
ws = [w for w in src["bundles"] if w["bundle"] == int(sys.argv[1])]
end, ox, oy, Le, sh, li = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6]), int(sys.argv[7])
es = [tuple(w["ends_a" if end == "A" else "ends_b"][0]) for w in ws]
nets = [w["nets"][0] for w in ws]
n = len(es)
c = (sum(e[0] for e in es) / n, sum(e[1] for e in es) / n)
x0, y0, x1, y1 = b["bbox"]
nx, ny = int(math.ceil((x1 - x0) / S.RES)) + 1, int(math.ceil((y1 - y0) / S.RES)) + 1
extra = ([np.zeros((nx, ny), bool), np.zeros((nx, ny), bool)], np.zeros((nx, ny), bool))
out = (ox, oy)
t = out if end == "A" else (-ox, -oy)
cr = lambda t, e, c: t[0] * (e[1] - c[1]) - t[1] * (e[0] - c[0])
order = sorted(range(n), key=lambda i: cr(t, es[i], c))
win = S.end_window(es, c, out, None)
cache = {}
legs, why = S.esc_legs(b, extra, es, nets, c, t, out, order, Le, li, sh, win, x0, y0, nx, ny, cache)
print("legs", None if legs is None else len(legs), why if legs is None else "")
# map
S.RES = S.FRES
D = S.dist_fields(b, set(), win[0], win[1], win[2], win[3], cache[id(win)]["ex"])
S.RES = 0.1
cx, cy = c
for yy in np.arange(cy - 9, cy + 9, 0.25):
    row = ""
    for xx in np.arange(cx - 12, cx + 12, 0.25):
        i, j = int(round((xx - win[0]) / S.FRES)), int(round((yy - win[1]) / S.FRES))
        ch = "#" if D[li][i, j] < S.W / 2 + S.CLR + S.LMARG else "."
        for lg in (legs or {}).values():
            for u, v in zip(lg, lg[1:]):
                m = max(int(math.dist(u, v) / 0.05), 1)
                for q in range(m + 1):
                    if abs(u[0] + (v[0] - u[0]) * q / m - xx) < .13 and abs(u[1] + (v[1] - u[1]) * q / m - yy) < .13:
                        ch = "o"
        row += ch
    print("%5.1f " % yy + row)
