import sys, json, math
from pathlib import Path
import numpy as np
sys.path.insert(0, ".")
from router.core import spine as S, plan as P
A = P._autopsy()
b = A.parse_board(Path("runs/builder/e241E/plain_input.kicad_pcb"))
src = json.loads(Path("runs/builder/e238x/plan/plan.json").read_text())
bd = [w for w in src["bundles"] if w["bundle"] == 0]
x0, y0, x1, y1 = b["bbox"]
nx, ny = int(math.ceil((x1 - x0) / S.RES)) + 1, int(math.ceil((y1 - y0) / S.RES)) + 1
k = int(sys.argv[1]); li = int(sys.argv[2])
w = bd[k]
D = S.dist_fields(b, {w["nets"][0]}, x0, y0, nx, ny)
e = w["ends_a"][0]
print("pin", e, "net", w["nets"][0])
cx, cy = float(sys.argv[3]), float(sys.argv[4])
for yy in np.arange(cy - 10, cy + 6, 0.5):
    row = ""
    for xx in np.arange(cx - 12, cx + 14, 0.5):
        i, j = int(round((xx - x0) / S.RES)), int(round((yy - y0) / S.RES))
        d = D[li][i, j]
        ch = "#" if d < S.W / 2 + S.CLR + S.MARG else "."
        if abs(xx - e[0]) < .26 and abs(yy - e[1]) < .26:
            ch = "P"
        row += ch
    print("%5.1f " % yy + row)
