f = "router/fr_keepout/lane_ribbon_lay.py"
s = open(f).read()
s = s.replace('G = 0.25\n', 'G = float(__import__("os").environ.get("E350_G", "0.25"))\nE350 = __import__("os").environ.get("E350_FIX", "") == "1"   # E350: pads enter the search as the exact segment-to-polygon distance (one clearance), not a grown raster\n', 1)
helper = '''
    _PD = {}
    _FOOT = {}

    def pad_free(layer, skip, hs, m):
        """E350: 4 orientations (perpendicular to DIRS[0..3]) of bool maps: a ribbon centreline cell is free when the segment of
        half length hs through it stays >= m from every foreign pad polygon (same test as valid(), fine steps of G/5)."""
        f_ = G / 5.0
        R = hs + m
        F = [np.ones((H, W), bool) for _ in range(4)]
        for p in allpads:
            if not p.IsOnLayer(layer) or p.GetNetCode() in skip:
                continue
            b = p.GetBoundingBox()
            fx0 = max(int(math.floor((tomm(b.GetLeft()) - R - X0) / f_)), 0); fx1 = min(int(math.ceil((tomm(b.GetRight()) + R - X0) / f_)), (W - 1) * 5)
            fy0 = max(int(math.floor((tomm(b.GetTop()) - R - Y0) / f_)), 0); fy1 = min(int(math.ceil((tomm(b.GetBottom()) + R - Y0) / f_)), (H - 1) * 5)
            if fx1 < fx0 or fy1 < fy0:
                continue
            k = (id(p), layer, fx0, fx1, fy0, fy1, round(m, 3))
            if k not in _PD:
                ii, jj = np.meshgrid(np.arange(fy0, fy1 + 1), np.arange(fx0, fx1 + 1), indexing="ij")
                pts = np.stack([X0 + jj.ravel() * f_, Y0 + ii.ravel() * f_], 1)
                _PD[k] = (_poly_dist(_padpoly(p, layer), pts).reshape(ii.shape) < m)
            Dm = _PD[k]
            oy, ox = (-fy0) % 5, (-fx0) % 5
            ci0, cj0 = (fy0 + oy) // 5, (fx0 + ox) // 5
            for o in range(4):
                fk = (o, round(hs, 3))
                if fk not in _FOOT:
                    dx, dy = DIRS[o]; nr = math.hypot(dx, dy); px, py = -dy / nr, dx / nr
                    K = int(math.ceil(hs / f_)) + 1
                    ft = np.zeros((2 * K + 1, 2 * K + 1), bool)
                    for t in np.arange(-hs, hs + 1e-9, f_ / 2):
                        ft[K + int(round(t * py / f_)), K + int(round(t * px / f_))] = True
                    _FOOT[fk] = ft
                bl = binary_dilation(Dm, structure=_FOOT[fk])[oy::5, ox::5]
                F[o][ci0:ci0 + bl.shape[0], cj0:cj0 + bl.shape[1]] &= ~bl
        return F

    def mk_free(layer, skip, w, clr, n_, pe_, rest, Wr_):
        """E350: free maps per direction = exact pad test & the old dilation of the rest (edge, laid copper)."""
        PF = pad_free(layer, skip, (n_ - 1) * pe_ / 2, w / 2 + clr - 0.03)
        return [PF[d % 4] & ~binary_dilation(rest, structure=line_elem(d, Wr_)) for d in range(8)]
'''
anchor = "    edge = np.zeros((H, W), bool)\n"
assert anchor in s
s = s.replace(anchor, helper + anchor, 1)
old = '''            obst = pad_mask(layer, skip, clr) | edge | laid_masks[layer]
            free_ = [~binary_dilation(obst, structure=line_elem(d, Wr)) for d in range(8)]   # once per layer, not per search
'''
new = '''            if E350:
                obst = edge | laid_masks[layer]
                free_ = mk_free(layer, skip, w, clr, n, pe, obst, Wr)
            else:
                obst = pad_mask(layer, skip, clr) | edge | laid_masks[layer]
                free_ = [~binary_dilation(obst, structure=line_elem(d, Wr)) for d in range(8)]   # once per layer, not per search
'''
assert old in s
s = s.replace(old, new, 1)
open(f, "w").write(s)
r = open("router/e346_run.py").read()
r = r.replace('m.ARMS["SN"]', 'm.ARMS["SF"] = dict(m.ARMS["SP"], E350_FIX="1")   # E350: search sees pads as the check does\nm.ARMS["SN"]', 1)
open("router/e346_run.py", "w").write(r)
