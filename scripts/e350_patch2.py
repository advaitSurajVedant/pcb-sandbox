f = "router/fr_keepout/lane_ribbon_lay.py"
s = open(f).read()
a = s.index("    _PD = {}\n")
b = s.index("    def mk_free(")
new = '''    _PD = {}
    _FOOT = {}
    _PB = {}

    def _pad_blocks(layer, hs, m):
        """E350: per pad on the layer: (net, first coarse row, first coarse col, 4 blocked maps by orientation). A ribbon centreline cell
        is blocked when the segment of half length hs through it (perpendicular to DIRS[o]) comes within m of the pad's true polygon
        (the test valid() makes); evaluated on a grid of G/5."""
        key = (layer, round(hs, 3), round(m, 3))
        if key in _PB:
            return _PB[key]
        f_ = G / 5.0
        R = hs + m
        out = []
        for p in allpads:
            if not p.IsOnLayer(layer):
                continue
            bb = p.GetBoundingBox()
            fx0 = max(int(math.floor((tomm(bb.GetLeft()) - R - X0) / f_)), 0); fx1 = min(int(math.ceil((tomm(bb.GetRight()) + R - X0) / f_)), (W - 1) * 5)
            fy0 = max(int(math.floor((tomm(bb.GetTop()) - R - Y0) / f_)), 0); fy1 = min(int(math.ceil((tomm(bb.GetBottom()) + R - Y0) / f_)), (H - 1) * 5)
            if fx1 < fx0 or fy1 < fy0:
                continue
            ii, jj = np.meshgrid(np.arange(fy0, fy1 + 1), np.arange(fx0, fx1 + 1), indexing="ij")
            pts = np.stack([X0 + jj.ravel() * f_, Y0 + ii.ravel() * f_], 1)
            Dm = (_poly_dist(_padpoly(p, layer), pts).reshape(ii.shape) < m)
            oy, ox = (-fy0) % 5, (-fx0) % 5
            bls = []
            if hs <= 0:
                one = Dm[oy::5, ox::5]
                bls = [one] * 4
            else:
                for o in range(4):
                    fk = (o, round(hs, 3))
                    if fk not in _FOOT:
                        dx, dy = DIRS[o]; nr = math.hypot(dx, dy); px, py = -dy / nr, dx / nr
                        K = int(math.ceil(hs / f_)) + 1
                        ft = np.zeros((2 * K + 1, 2 * K + 1), bool)
                        for t in np.arange(-hs, hs + 1e-9, f_ / 2):
                            ft[K + int(round(t * py / f_)), K + int(round(t * px / f_))] = True
                        _FOOT[fk] = ft
                    bls.append(binary_dilation(Dm, structure=_FOOT[fk])[oy::5, ox::5])
            out.append((p.GetNetCode(), (fy0 + oy) // 5, (fx0 + ox) // 5, bls))
        _PB[key] = out
        return out

    def pad_free(layer, skip, hs, m, win=None):
        """4 bool maps (free = not blocked by a foreign pad) over the board or over win = (i0, i1, j0, j1)."""
        i0, i1, j0, j1 = win if win else (0, H, 0, W)
        F = [np.ones((i1 - i0, j1 - j0), bool) for _ in range(4)]
        for nc_, ci0, cj0, bls in _pad_blocks(layer, hs, m):
            if nc_ in skip:
                continue
            h_, w_ = bls[0].shape
            a0, a1, b0, b1 = max(ci0, i0), min(ci0 + h_, i1), max(cj0, j0), min(cj0 + w_, j1)
            if a1 <= a0 or b1 <= b0:
                continue
            for o in range(4):
                F[o][a0 - i0:a1 - i0, b0 - j0:b1 - j0] &= ~bls[o][a0 - ci0:a1 - ci0, b0 - cj0:b1 - cj0]
        return F

'''
s = s[:a] + new + s[b:]
s = s.replace("edge=edge, laid_masks=laid_masks, line_elem=line_elem,", "edge=edge, laid_masks=laid_masks, line_elem=line_elem, pad_free=pad_free, E350=E350,", 1)
open(f, "w").write(s)

g = "router/fr_keepout/e340_replay_lay.py"
t = open(g).read()
old = '''        ob = (C.pad_mask(L, skip, clr) | C.edge | C.laid_masks[L] | Mg[L])[i0:i1, j0:j1].copy()
        for (ci, cj) in (ia, ib):
            ob[max(ci - i0 - 3, 0):max(ci - i0 + 4, 0), max(cj - j0 - 3, 0):max(cj - j0 + 4, 0)] = False
        fr = [~binary_dilation(ob, structure=C.line_elem(d, Ww)) for d in range(8)]
'''
new2 = '''        if C.E350:   # E350: pads as the exact distance (one clearance), the rest (edge, copper laid) as before
            ob = (C.edge | C.laid_masks[L] | Mg[L])[i0:i1, j0:j1].copy()
            for (ci, cj) in (ia, ib):
                ob[max(ci - i0 - 3, 0):max(ci - i0 + 4, 0), max(cj - j0 - 3, 0):max(cj - j0 + 4, 0)] = False
            pf = C.pad_free(L, skip, 0.0, w / 2 + clr - 0.03, (i0, i1, j0, j1))[0]
            for (ci, cj) in (ia, ib):
                pf[max(ci - i0 - 1, 0):max(ci - i0 + 2, 0), max(cj - j0 - 1, 0):max(cj - j0 + 2, 0)] = True
            fr = [pf & ~binary_dilation(ob, structure=C.line_elem(d, Ww)) for d in range(8)]
        else:
            ob = (C.pad_mask(L, skip, clr) | C.edge | C.laid_masks[L] | Mg[L])[i0:i1, j0:j1].copy()
            for (ci, cj) in (ia, ib):
                ob[max(ci - i0 - 3, 0):max(ci - i0 + 4, 0), max(cj - j0 - 3, 0):max(cj - j0 + 4, 0)] = False
            fr = [~binary_dilation(ob, structure=C.line_elem(d, Ww)) for d in range(8)]
'''
assert old in t
t = t.replace(old, new2, 1)
open(g, "w").write(t)
