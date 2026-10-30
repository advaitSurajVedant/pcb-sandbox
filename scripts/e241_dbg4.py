"""E241 debug: each pin of bus 0 end B alone to a target 6 mm up (no other legs): which can leave?"""
import sys, json, math
from pathlib import Path
sys.path.insert(0, ".")
from router.core import spine as S, plan as P
A = P._autopsy()
b = A.parse_board(Path("runs/builder/e241E/plain_input.kicad_pcb"))
src = json.loads(Path("runs/builder/e238x/plan/plan.json").read_text())
ws = [w for w in src["bundles"] if w["bundle"] == 0]
S.RES = S.FRES
for w in ws:
    e = w["ends_b"][0]
    x0, y0 = e[0] - 6, e[1] - 10
    nx, ny = int(12 / S.FRES), int(14 / S.FRES)
    D = S.dist_fields(b, {w["nets"][0]}, x0, y0, nx, ny, None)
    for dx in (0, -1.27, 1.27):
        g = (e[0] + dx, e[1] - 6)
        p = S.leg_astar(D, x0, y0, nx, ny, 0, e, g)
        print(w["nets"][0], dx, None if p is None else [(round(a, 2), round(c, 2)) for a, c in p][:6])
