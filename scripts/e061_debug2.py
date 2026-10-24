"""Debug: component sizes of the raster count for a board (core-only run in the board dir)."""
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
code = """
import sys, numpy as np
from scipy import ndimage as ndi
from router.fr_keepout import plan_input
from router.bundle_core import spaces
d = plan_input.load(sys.argv[1], None)
sp = spaces.Spaces(d, pads=spaces.pads_from_board(sys.argv[1]), outline=spaces.outline_from_board(sys.argv[1]))
print('res', sp.res, sp.nx, sp.ny, 'c', sp.c, 'w', sp.w)
for L in sp.layers:
    free = ~sp.blk[L]
    u = ndi.binary_opening(free, structure=sp.se)
    lab, n = ndi.label(u)
    sizes = np.bincount(lab.ravel())[1:]
    print(L, n, sorted((sizes * sp.res ** 2).round(2).tolist(), reverse=True)[:6])
    cs = ndi.center_of_mass(u, lab, list(range(2, 8)))
    print([(round(sp.x0 + x * sp.res, 1), round(sp.y0 + y * sp.res, 1)) for y, x in cs])
"""
r = subprocess.run(["/usr/bin/python3", "-c", code, sys.argv[1]], capture_output=True, text=True, cwd=ROOT)
print(r.stdout[-1500:], r.stderr[-500:])
