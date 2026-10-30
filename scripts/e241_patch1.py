import re
p = "router/core/spine.py"
s = open(p).read()
helpers = '''
MODE = "S"                       # E241: "S" = old straight/taper-free ends, "E" = per-pin legs through the pad field to entry slots
LE_LIST = (2.5, 3.5, 4.5, 6.0, 8.0)   # mm from the pin-row centre to the slot line


def leg_astar(Dk, x0, y0, nx, ny, li, s, g, relax_r=0.5):
    """one pin leg: 8-neighbour A* on layer li of the exact field Dk (window cropped), start/goal relaxed near the ends. -> [(x, y)] or None"""
    pad = 7.0
    xa, xb = min(s[0], g[0]) - pad, max(s[0], g[0]) + pad
    ya, yb = min(s[1], g[1]) - pad, max(s[1], g[1]) + pad
    i0, i1 = max(int((xa - x0) / RES), 0), min(int((xb - x0) / RES) + 1, nx)
    j0, j1 = max(int((ya - y0) / RES), 0), min(int((yb - y0) / RES) + 1, ny)
    d = Dk[li][i0:i1, j0:j1]
    thr = W / 2 + CLR + MARG
    free = d > thr
    cs = (int(round((s[0] - x0) / RES)) - i0, int(round((s[1] - y0) / RES)) - j0)
    cg = (int(round((g[0] - x0) / RES)) - i0, int(round((g[1] - y0) / RES)) - j0)
    r = int(relax_r / RES)
    for c in (cs, cg):
        a0, a1, b0, b1 = max(c[0] - r, 0), min(c[0] + r + 1, free.shape[0]), max(c[1] - r, 0), min(c[1] + r + 1, free.shape[1])
        free[a0:a1, b0:b1] |= d[a0:a1, b0:b1] > W / 2 + CLR - 0.02
    if not (0 <= cs[0] < free.shape[0] and 0 <= cs[1] < free.shape[1] and 0 <= cg[0] < free.shape[0] and 0 <= cg[1] < free.shape[1]):
        return None
    if not free[cs] or not free[cg]:
        return None
    pq, best, prev = [(0.0, 0.0, cs)], {cs: 0.0}, {}
    nbr = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]
    n = 0
    while pq:
        f, gc, u = heapq.heappop(pq)
        if gc > best.get(u, 1e18):
            continue
        if u == cg:
            break
        n += 1
        if n > 400000:
            return None
        for di, dj in nbr:
            a, c = u[0] + di, u[1] + dj
            if 0 <= a < free.shape[0] and 0 <= c < free.shape[1] and free[a, c]:
                nc = gc + RES * (1.4142 if di and dj else 1.0)
                if nc < best.get((a, c), 1e18):
                    best[(a, c)], prev[(a, c)] = nc, u
                    heapq.heappush(pq, (nc + math.hypot(a - cg[0], c - cg[1]) * RES, nc, (a, c)))
    if cg not in best:
        return None
    cells, u = [cg], cg
    while u in prev:
        u = prev[u]
        cells.append(u)
    cells.reverse()
    xy = [(x0 + (c[0] + i0) * RES, y0 + (c[1] + j0) * RES) for c in cells]

    def ok(x, y):
        i, j = int(round((x - x0) / RES)) - i0, int(round((y - y0) / RES)) - j0
        return 0 <= i < free.shape[0] and 0 <= j < free.shape[1] and bool(free[i, j])
    q = smooth(xy, ok)
    q[0], q[-1] = tuple(s), tuple(g)
    return q


def stamp_leg(Dk, x0, y0, nx, ny, li, pts):
    """other pins' legs must stay W + CLR from this one: lower Dk on layer li round the leg"""
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    R = 2.0
    i0, i1 = max(int((min(xs) - R - x0) / RES), 0), min(int((max(xs) + R - x0) / RES) + 1, nx)
    j0, j1 = max(int((min(ys) - R - y0) / RES), 0), min(int((max(ys) + R - y0) / RES) + 1, ny)
    m = np.zeros((i1 - i0, j1 - j0), bool)
    for u, v in zip(pts, pts[1:]):
        k = max(int(math.dist(u, v) / (RES / 2)), 1)
        for q in range(k + 1):
            i = int(round((u[0] + (v[0] - u[0]) * q / k - x0) / RES)) - i0
            j = int(round((u[1] + (v[1] - u[1]) * q / k - y0) / RES)) - j0
            if 0 <= i < m.shape[0] and 0 <= j < m.shape[1]:
                m[i, j] = True
    dd = ndimage.distance_transform_edt(~m) * RES - W / 2
    Dk[li][i0:i1, j0:j1] = np.minimum(Dk[li][i0:i1, j0:j1], dd)


def esc_legs(b, own_nets, extra, es, nets, c, t, order, Le, li, x0, y0, nx, ny, cache):
    """E241: for the pins es (nets: their net names) of one bus end, the legs pin -> slot k on the line Le before c (t = travel direction of the spine, order = pins left to right).
    Outermost lanes first so legs do not cross. -> (list of leg point lists per pin index, slots) or (None, why)"""
    n = len(es)
    t = np.array(t, float)
    nrm = np.array([-t[1], t[0]])
    slots = {}
    for k, i in enumerate(order):
        slots[i] = tuple(np.array(c) - t * Le + nrm * (k - (n - 1) / 2) * PITCH)
    # fields: per net (own pads free for its own leg), all other copper obstacles, earlier legs stamped
    legs = {}
    sorder = sorted(range(n), key=lambda i: -abs(order.index(i) - (n - 1) / 2))
    for i in sorder:
        key = (nets[i], li)
        if key not in cache:
            cache[key] = dist_fields(b, {nets[i]}, x0, y0, nx, ny, extra)
        Dk = cache[key]
        Dk = [d.copy() for d in Dk] if False else Dk
        # temporarily lower around earlier legs of this end
        saved = []
        for j, lg in legs.items():
            pass
        legs_i = None
        Dw = [Dk[0], Dk[1]]
        # stamp earlier legs on a private window copy
        if legs:
            Dw = [Dk[0].copy(), Dk[1].copy()]
            for j, lg in legs.items():
                stamp_leg(Dw, x0, y0, nx, ny, li, lg)
        pts = leg_astar(Dw, x0, y0, nx, ny, li, es[i], slots[i])
        if pts is None:
            return None, "leg %d blocked" % i
        legs[i] = pts
    return legs, slots

'''
s = s.replace("\ndef run(inp, planf, out):", helpers + "\ndef run(inp, planf, out):")
open(p, "w").write(s)
