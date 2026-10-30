import sys, json, math
from pathlib import Path
import numpy as np
sys.path.insert(0, ".")
from router.core import spine as S, plan as P
A = P._autopsy()
b = A.parse_board(Path("runs/builder/e241E/plain_input.kicad_pcb"))
src = json.loads(Path("runs/builder/e238x/plan/plan.json").read_text())
bd = [w for w in src["bundles"] if w["bundle"] == 0]
e = bd[0]["ends_a"][0]
print("pin", e, "bbox", b["bbox"])
S.RES = 0.05
wx0, wy0 = e[0] - 4, e[1] - 6
nx, ny = 296, 201
D = S.dist_fields(b, {bd[0]["nets"][0]}, wx0, wy0, nx, ny, None)
for li in (0, 1):
    print(li, [round(float(D[li][int(round((e[0] + dx - wx0) / .05)), int(round((e[1] + dy - wy0) / .05))]), 2) for dx in (-.3, 0, .3) for dy in (-.3, 0, .3)])
N0 = bd[0]["nets"][0]
obs = S.raster(b, {N0}, wx0, wy0, nx, ny)
print("obs at pin", obs[0][80, 120], obs[0].sum(), obs[0].shape)
S.RES = 0.1
obs = S.raster(b, {N0}, wx0, wy0, 148, 100)
print("coarse obs at pin", obs[0][40, 60], obs[0].sum())
names = b["nets"]
for p in b["pads"]:
    if abs(p[0] - e[0]) < 1 and abs(p[1] - e[1]) < 1:
        print("pad", [round(v, 2) if isinstance(v, float) else v for v in p[:9]], names[p[7]])
print("tracks near", [t for t in b["tracks"] if min(math.dist(t[:2], e), math.dist(t[2:4], e)) < 2][:3], "vias", [v for v in b["vias"] if math.dist(v[:2], e) < 2][:3], len(b["tracks"]))
S.RES = 0.05
names = b["nets"]
import numpy as _n
for p in b["pads"]:
    x, y, pw, ph, pa, shape, mask, net = p[:8]
    if names[net] != N0 and abs(x - e[0]) < 6 and abs(y - e[1]) < 6 and (abs(x - e[0]) < pw / 2 + .5 and abs(y - e[1]) < ph / 2 + .5):
        print("near pad", round(x, 2), round(y, 2), pw, ph, pa, names[net], p[8])
print("N0 pads", [(round(p[0], 1), round(p[1], 1)) for p in b["pads"] if names[p[7]] == N0])
obs = S.raster(b, {N0}, wx0, wy0, nx, ny)
ii = _n.argwhere(obs[0][60:100, 100:140])
print("blocked cells in 2x2mm around pin:", len(ii), "of", 40 * 40)
print("pads total", len(b["pads"]), "pad0", b["pads"][0][:9])
for nm, mod in (("no tracks", dict(tracks=[])), ("no vias", dict(vias=[])), ("no pads", dict(pads=[]))):
    bb = dict(b); bb.update(mod)
    o = S.raster(bb, {N0}, wx0, wy0, nx, ny)
    print(nm, int(o[0][60:100, 100:140].sum()))
