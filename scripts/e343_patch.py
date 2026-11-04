import re
p="router/fr_keepout/lane_ribbon_lay.py"
s=open(p).read()
old="""        m = np.zeros((H, W), bool)
        if EXACT:
            clr = 0.0
        for p in allpads:
            if not p.IsOnLayer(layer) or p.GetNetCode() in skip:
                continue
"""
new="""        m = np.zeros((H, W), bool)
        if EXACT and E343:   # E343: search blocks cells within clr (+0.03 slack) of the TRUE pad polygon, as the check does
            r_ = clr + 0.03
            for p in allpads:
                if not p.IsOnLayer(layer) or p.GetNetCode() in skip:
                    continue
                b = p.GetBoundingBox()
                i0, j0 = ridx(tomm(b.GetLeft()) - r_ - G, tomm(b.GetTop()) - r_ - G); i1, j1 = ridx(tomm(b.GetRight()) + r_ + G, tomm(b.GetBottom()) + r_ + G)
                i0, j0, i1, j1 = max(i0, 0), max(j0, 0), min(i1, H - 1), min(j1, W - 1)
                if i1 < i0 or j1 < j0:
                    continue
                ii, jj = np.meshgrid(np.arange(i0, i1 + 1), np.arange(j0, j1 + 1), indexing="ij")
                pts = np.stack([X0 + jj.ravel() * G, Y0 + ii.ravel() * G], 1)
                d = _poly_dist(_padpoly(p, layer), pts).reshape(ii.shape)
                m[i0:i1 + 1, j0:j1 + 1] |= d < r_
            return m
        if EXACT:
            clr = 0.0
        for p in allpads:
            if not p.IsOnLayer(layer) or p.GetNetCode() in skip:
                continue
"""
assert old in s
open(p,"w").write(s.replace(old,new))
