import sys, math, numpy as np
sys.path.insert(0, '/home/advait/pcb-sandbox')
from scipy.ndimage import binary_dilation
from router.fr_keepout import lane_ribbon_lay as L
rng = np.random.default_rng(1)
D = rng.random((120, 140)) < 0.03
for n in (9, 61):
    h = n // 2
    ft = np.zeros((n, n), bool); ft[h, :] = True
    a = binary_dilation(D, structure=ft)
    b = L._line_dil(D, ft, ('q', n))
    br = np.zeros_like(D)
    for dx in range(-h, h + 1):
        br |= L._shift(D, 0, dx)
    print(n, a.sum(), b.sum(), br.sum(), (a != b).sum(), (br != b).sum())
