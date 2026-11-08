p = 'router/fr_keepout/lanes.py'
s = open(p).read()
helper = '''E453 = os.environ.get("PCB_E453", "") == "1"  # E453: the gap bend snaps to the real pad gap, runs straight past the pin row, jogs after it
E453_MARGIN = 0.3  # mm of lead beyond the pin row's keepout before the jog


def _e453_bend(poly, m, T, h, ck, layer):
    """Like _e448_bend, but T is slid across the row to the nearest real gap between pads, and the lead runs straight (along
    the ribbon direction) until past the pin row's keepout; the sideways jog is made beyond it. Returns (poly, segs) where segs are
    the segments to check: jog-in, lead, jog-out."""
    best = None
    for i in range(len(poly) - 1):
        a, b = poly[i], poly[i + 1]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L2 = dx * dx + dy * dy
        if L2 < 1e-12:
            continue
        t = max(0.0, min(1.0, ((m[0] - a[0]) * dx + (m[1] - a[1]) * dy) / L2))
        q = (a[0] + t * dx, a[1] + t * dy)
        dd = math.dist(q, m)
        if best is None or dd < best[0]:
            best = (dd, i, q, (dx, dy))
    if best is None:
        return None, None
    _, i, q, (dx, dy) = best
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    r = ck.w / 2 + ck.c
    lt = lambda P: P[0] * nx + P[1] * ny   # lateral coordinate (across the row)
    ls = lambda P: P[0] * ux + P[1] * uy   # longitudinal (along the ribbon)
    # pads of the row: near T longitudinally (within 2 cells of h) and within 3 pitches laterally
    near = []
    for rect, ly in ck.pads:
        if ly and layer not in ly:
            continue
        cs = [(rect[0], rect[1]), (rect[2], rect[1]), (rect[2], rect[3]), (rect[0], rect[3])]
        lat = [lt(c) for c in cs]
        lon = [ls(c) for c in cs]
        if min(lon) - 2 * h < ls(T) < max(lon) + 2 * h and min(lat) - 3 * h < lt(T) < max(lat) + 3 * h:
            near.append((min(lat) - r, max(lat) + r, min(lon) - r, max(lon) + r))
    # free lateral gaps between inflated pad intervals
    ivs = sorted((a_, b_) for a_, b_, _, _ in near)
    merged = []
    for a_, b_ in ivs:
        if merged and a_ <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], b_)
        else:
            merged.append([a_, b_])
    t0 = lt(T)
    for a_, b_ in merged:
        if a_ < t0 < b_:   # T sits inside a pad's keepout: slide to the nearer side of this block if it is free
            lo, hi = a_ - 1e-3, b_ + 1e-3
            t0 = lo if abs(t0 - lo) < abs(t0 - hi) else hi
            break
    if near:
        s0 = min(c for _, _, c, _ in near) - E453_MARGIN
        s1 = max(d for _, _, _, d in near) + E453_MARGIN
    else:
        s0, s1 = ls(T) - h, ls(T) + h
    s0, s1 = min(s0, ls(T) - h), max(s1, ls(T) + h)
    dt = t0 - lt(T)
    T2 = (T[0] + nx * dt, T[1] + ny * dt)
    sT = ls(T)
    pin = (T2[0] + ux * (s0 - sT), T2[1] + uy * (s0 - sT))
    pout = (T2[0] + ux * (s1 - sT), T2[1] + uy * (s1 - sT))
    jog = 0.5 * h
    sq = sum(math.dist(poly[k], poly[k + 1]) for k in range(i)) + math.dist(poly[i], q)
    a_in = max(sT - s0, 0) if False else None
    # cut by projection onto the ribbon direction at q: keep poly points more than (|s0-sq_s| + jog) before / after
    sqs = ls(q)
    pre, post = [], []
    for k, pt in enumerate(poly):
        if ls(pt) < s0 - jog and k <= i:
            pre.append(pt)
        elif ls(pt) > s1 + jog and k > i:
            post.append(pt)
    if not pre or not post:
        return None, None
    return pre + [pin, pout] + post, (pre[-1], pin, pout, post[0])


'''
s = s.replace('E448_LEAD = float(', helper + 'E448_LEAD = float(', 1)
old = '''                    np_, tri = _e448_bend(poly, mid, T, grid.cell * E448_LEAD)
'''
new = '''                    if E453:
                        np_, tri = _e453_bend(poly, mid, T, grid.cell * E448_LEAD, ck, p["layer"])
                    else:
                        np_, tri = _e448_bend(poly, mid, T, grid.cell * E448_LEAD)
'''
assert old in s
s = s.replace(old, new, 1)
open(p, 'w').write(s)
