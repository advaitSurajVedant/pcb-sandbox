import sys, math, json, collections
sys.path.insert(0, 'scripts')
import numpy as np
import e496_corridor as c

R = c.R
res = {}
for arm in 'PO':
    segs, vias = c.load(R + arm + '/routed.kicad_pcb')
    kk = [(s, np.array([s[0], s[1]]), np.array([s[2], s[3]])) for s in segs if s[5][-3:] in c.KK]
    kp = []
    kl = []
    for s in segs:
        if s[5][-3:] not in c.KK:
            continue
        L = math.hypot(s[2] - s[0], s[3] - s[1])
        k = max(1, int(L / 0.2))
        for i in range(k + 1):
            kp.append((s[0] + (s[2] - s[0]) * i / k, s[1] + (s[3] - s[1]) * i / k))
            kl.append(s[4])
    kp = np.array(kp)
    kt = c.cKDTree(kp)
    tab = collections.Counter()
    for x1, y1, x2, y2, l, n in segs:
        if n[-3:] in c.KK:
            continue
        L = math.hypot(x2 - x1, y2 - y1)
        if L == 0:
            continue
        k = max(1, int(L / 0.2))
        dx, dy = (x2 - x1) / L, (y2 - y1) / L
        P = np.array([(x1 + (x2 - x1) * i / k, y1 + (y2 - y1) * i / k) for i in range(k + 1)])
        cx = np.floor(P / c.CELL).astype(int)
        near = np.array([any((a + i, b + j) in c.OCC for i in (-1, 0, 1) for j in (-1, 0, 1)) for a, b in cx])
        if not near.any():
            continue
        Q = P[near]
        d, idx = c.tree.query(Q)
        m = d <= c.W
        if not m.any():
            continue
        cr = np.abs(c.dirs[idx[m]] @ np.array([dx, dy])) < 0.707
        Qm = Q[m][cr]
        if not len(Qm):
            continue
        dk, ik = kt.query(Qm)
        for dd, ii in zip(dk, ik):
            if dd <= c.W:
                tab[l + ' crosser / KK ' + kl[ii]] += L / k
    res[arm] = {k: round(v, 1) for k, v in tab.items()}
    print(arm, res[arm])
json.dump(res, open('runs/builder/e496/pcross.json', 'w'), indent=1)
