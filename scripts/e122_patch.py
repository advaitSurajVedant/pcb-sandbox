p = "router/learn/restore/env.py"
s = open(p).read()
NEW_WIN = '''def pick_window(b, side=20.0, max_conns=60):
    """E122: the densest square (side mm, stride 2.5 mm) of copper (track length + 2 mm per via); returns the nets with copper
    whose midpoint is inside it and no zone, 2..8 pads. Shrinks the side (20, 15, 25 mm) until at most max_conns connections."""
    import numpy as np
    zone_nets = {z[1] for z in b["zones"] if z[1]}
    npads = {}
    for p in b["pads"]:
        if p[7]:
            npads[p[7]] = npads.get(p[7], 0) + 1
    pts = [((t[0] + t[2]) / 2, (t[1] + t[3]) / 2, math.hypot(t[2] - t[0], t[3] - t[1]), t[6]) for t in b["tracks"] if t[6]]
    pts += [(v[0], v[1], 2.0, v[4]) for v in b["vias"] if v[4]]
    if not pts:
        return [], (0, 0, 0, 0), 0
    P = np.array([(x, y, w) for x, y, w, _ in pts])
    K = [k for *_, k in pts]
    out = ([], (0, 0, 0, 0), 0)
    for sd in (side, 15.0, 25.0):
        best, bw = -1, None
        for x in np.arange(P[:, 0].min(), P[:, 0].max() + 0.1, 2.5):
            for y in np.arange(P[:, 1].min(), P[:, 1].max() + 0.1, 2.5):
                m = np.logical_and(np.logical_and(P[:, 0] >= x, P[:, 0] < x + sd), np.logical_and(P[:, 1] >= y, P[:, 1] < y + sd))
                v = P[m, 2].sum()
                if v > best:
                    best, bw = v, (x, y, x + sd, y + sd)
        ins = {K[i] for i in range(len(K)) if bw[0] <= P[i, 0] < bw[2] and bw[1] <= P[i, 1] < bw[3]}
        nets = [k for k in ins if k not in zone_nets and 2 <= npads.get(k, 0) <= 8]
        conns = sum(npads[k] - 1 for k in nets)
        out = (nets, bw, conns)
        if conns <= max_conns:
            break
    return out


def route_weighted(F, k, L, p, q, margin=9.0, halo=3.0, max_exp=250000, attract=None):'''
s = s.replace("def route_weighted(F, k, L, p, q, margin=9.0, halo=3.0, max_exp=250000):", NEW_WIN)
s = s.replace("    wt = (1.0 + halo * near).ravel().tolist()", '''    wtm = 1.0 + halo * near
    if attract is not None:   # E122 bundle: free cells beside copper of net `attract` cost half
        ar = (sub == attract)
        nb = np.zeros_like(ar)
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                nb |= np.roll(np.roll(ar, dy, 0), dx, 1)
        wtm = np.where(np.logical_and(nb, free), np.minimum(wtm, 1.0) * 0.5, wtm)
    wt = wtm.ravel().tolist()''')
s = s.replace("    def __init__(self, bid, tmp, ratio=0.08, seed=0):", "    def __init__(self, bid, tmp, ratio=0.08, seed=0, window=None):")
s = s.replace("        self.removed, self.nconn_removed, self.total = pick_nets(b0, ratio, seed)\n", '''        self.window = None
        if window:
            from collections import Counter
            self.removed, self.window, self.nconn_removed = pick_window(b0, window)
            self.total = sum(max(0, v - 1) for v in Counter(p[7] for p in b0["pads"] if p[7]).values())
        else:
            self.removed, self.nconn_removed, self.total = pick_nets(b0, ratio, seed)
''')
open(p, "w").write(s)
