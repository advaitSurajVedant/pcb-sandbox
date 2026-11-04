import sys, math, numpy as np
sys.path.insert(0, '/home/advait/pcb-sandbox')
from scipy.ndimage import binary_dilation
from router.fr_keepout import lane_ribbon_lay as L
rng = np.random.default_rng(1)
D = rng.random((120, 140)) < 0.03
bad = 0
for hs in (0.3, 1.7, 3.8):
    for o in range(4):
        f_ = 0.01
        dx, dy = [(1, 0), (0, 1), (1, 1), (1, -1)][o]
        nr = math.hypot(dx, dy)
        px, py = -dy / nr, dx / nr
        K = int(math.ceil(hs / f_)) + 1
        ft = np.zeros((2 * K + 1, 2 * K + 1), bool)
        for t in np.arange(-hs, hs + 1e-9, f_ / 2):
            ft[K + int(round(t * py / f_)), K + int(round(t * px / f_))] = True
        a = binary_dilation(D, structure=ft)
        b = L._line_dil(D, ft, (o, hs))
        bad += int((a != b).sum())
        print(o, hs, L._LD[(o, hs)] is not None, (a != b).sum())
print("bad", bad)
