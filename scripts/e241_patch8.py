p = "router/core/spine.py"
s = open(p).read()
a = s.index("def esc_legs(")
b = s.index("\ndef _ends(")
new = '''FRES = 0.05      # E241: leg grid (pad-row gaps are 0.8 mm: the 0.1 mm grid with its margin closes them)
LMARG = 0.02


def end_window(es, c, out, nrm):
    """window (x0, y0, nx, ny) at FRES that holds the pins, the slot lines and the room between"""
    pts = [np.array(e, float) for e in es]
    pts += [np.array(c) + np.array(out, float) * (max(LE_LIST) + 1.5) + nrm * sh for sh in (min(SHIFTS) - 3, max(SHIFTS) + 3)]
    pts += [np.array(c) - np.array(out, float) * 1.5]
    A = np.array(pts)
    lo, hi = A.min(0) - 3.0, A.max(0) + 3.0
    return float(lo[0]), float(lo[1]), int((hi[0] - lo[0]) / FRES) + 1, int((hi[1] - lo[1]) / FRES) + 1


def window_extra(extra, x0, y0, nx, ny, win):
    """earlier buses' copper (coarse global rasters) cut to the window and repeated to FRES"""
    wx0, wy0, wnx, wny = win

    def cut(a):
        i0, j0 = int(round((wx0 - x0) / RES)), int(round((wy0 - y0) / RES))
        out = np.zeros((wnx, wny), bool)
        cn, cm = wnx // 2 + 2, wny // 2 + 2
        sub = a[max(i0, 0):i0 + cn, max(j0, 0):j0 + cm]
        up = np.repeat(np.repeat(sub, 2, 0), 2, 1)
        oi, oj = max(-i0, 0) * 2, max(-j0, 0) * 2
        up = up[:wnx - oi, :wny - oj]
        out[oi:oi + up.shape[0], oj:oj + up.shape[1]] = up
        return out
    return ([cut(extra[0][0]), cut(extra[0][1])], cut(extra[1]))


def esc_legs(b, extra, es, nets, c, t, out, order, Le, li, shift, win, x0, y0, nx, ny, cache):
    """E241: legs of one bus end: pin -> slot k on the line Le beyond c (shifted sideways), on layer li, exact fine grid.
    t = travel direction of the spine, order = pins left to right. Outermost lanes first so legs never cross.
    -> (dict pin index -> [(x, y)], slots) or (None, why)"""
    global RES
    n = len(es)
    t = np.array(t, float)
    nrm = np.array([-t[1], t[0]])
    wx0, wy0, wnx, wny = win
    slots = {i: tuple(np.array(c) + np.array(out, float) * Le + nrm * (shift + (k - (n - 1) / 2) * SLOT_P)) for k, i in enumerate(order)}
    sorder = sorted(range(n), key=lambda i: -abs(order.index(i) - (n - 1) / 2))
    legs = {}
    old = RES
    RES = FRES
    try:
        if "ex" not in cache.setdefault(id(win), {}):
            cache[id(win)]["ex"] = window_extra(extra, x0, y0, nx, ny, win)
        for i in sorder:
            key = (id(win), nets[i])
            if key not in cache:
                cache[key] = dist_fields(b, {nets[i]}, wx0, wy0, wnx, wny, cache[id(win)]["ex"])
            Dw = cache[key]
            if legs:
                Dw = [Dw[0].copy(), Dw[1].copy()]
                for lg in legs.values():
                    stamp_leg(Dw, wx0, wy0, wnx, wny, li, lg)
            pts = leg_astar(Dw, wx0, wy0, wnx, wny, li, es[i], slots[i])
            if pts is None:
                return None, "leg %d blocked" % i
            legs[i] = pts
    finally:
        RES = old
    return legs, slots

'''
s = s[:a] + new + s[b:]
# leg_astar margins and reachability
s = s.replace("    thr = W / 2 + CLR + MARG\n    free = d > thr", "    thr = W / 2 + CLR + LMARG\n    free = d > thr")
s = s.replace("    pad = 7.0\n", "    pad = 4.0\n")
s = s.replace("    if not free[cs] or not free[cg]:\n        return None\n", "    if not free[cs] or not free[cg]:\n        return None\n    lab, _ = ndimage.label(free, structure=np.ones((3, 3)))\n    if lab[cs] != lab[cg]:\n        return None\n")
s = s.replace("dd = ndimage.distance_transform_edt(~m) * RES - W / 2 + MARG - 0.03", "dd = ndimage.distance_transform_edt(~m) * RES - W / 2 + LMARG - 0.01")
s = s.replace("free[a0:a1, b0:b1] |= d[a0:a1, b0:b1] > W / 2 + CLR - 0.02", "free[a0:a1, b0:b1] |= d[a0:a1, b0:b1] > W / 2 + CLR - 0.03")
# caller
s = s.replace("lg_, sl_ = esc_legs(b, own, extra, es_, nets_, c_, t_, o_, ord_, Le, li_, sh, D, x0, y0, nx, ny, legcache)", "lg_, sl_ = esc_legs(b, extra, es_, nets_, c_, t_, o_, ord_, Le, li_, sh, wins[nm_], x0, y0, nx, ny, legcache)")
s = s.replace("                        res_ = {}\n", "                        res_ = {}\n                        wins = {'A': end_window(ea, ca, pa_dir, np.array([-pa_dir[1], pa_dir[0]])), 'B': end_window(eb, cb, pb_dir, np.array([pb_dir[1], -pb_dir[0]]))}\n")
open(p, "w").write(s)
