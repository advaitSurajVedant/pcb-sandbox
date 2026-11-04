f = 'router/fr_keepout/lane_ribbon_lay.py'
s = open(f).read()
a = s.index("        key = (layer, round(hs, 3), round(m, 3), wbox)\n        if key in _PB:")
b = s.index("    def pad_free(layer, skip, hs, m, win=None):")
new = '''        key = (layer, round(hs, 3), round(m, 3))   # E353: per-pad cache across windows (the pad map was rebuilt for every bundle window)
        cache = _PB.setdefault(key, {})
        f_ = G / 5.0
        R = hs + m
        out = []
        for pi, p in enumerate(allpads):
            if not p.IsOnLayer(layer):
                continue
            bb = p.GetBoundingBox()
            if wbox is not None and (tomm(bb.GetRight()) + R < wbox[0] or tomm(bb.GetLeft()) - R > wbox[1] or tomm(bb.GetBottom()) + R < wbox[2] or tomm(bb.GetTop()) - R > wbox[3]):
                continue
            if pi in cache:
                if cache[pi] is not None:
                    out.append(cache[pi])
                continue
            fx0 = max(int(math.floor((tomm(bb.GetLeft()) - R - X0) / f_)), 0); fx1 = min(int(math.ceil((tomm(bb.GetRight()) + R - X0) / f_)), (W - 1) * 5)
            fy0 = max(int(math.floor((tomm(bb.GetTop()) - R - Y0) / f_)), 0); fy1 = min(int(math.ceil((tomm(bb.GetBottom()) + R - Y0) / f_)), (H - 1) * 5)
            if fx1 < fx0 or fy1 < fy0:
                cache[pi] = None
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
            cache[pi] = (p.GetNetCode(), (fy0 + oy) // 5, (fx0 + ox) // 5, bls)
            out.append(cache[pi])
        return out

'''
s = s[:a] + new + s[b:]
open(f, 'w').write(s)
