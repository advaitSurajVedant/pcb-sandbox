"""E343: replace the shapely pad helpers by numpy ones (the KiCad python has no shapely)."""
p = "router/fr_keepout/lane_ribbon_lay.py"
s = open(p).read()
a = s.index("def _padpoly(")
b = s.index("def _cause(")
c = s.index("    if d >= w / 2 + clr - 0.03:", b)
new = '''def _padpoly(pd, layer):
    """outlines of the pad's true shape on the layer as arrays of (x, y) mm."""
    k = (id(pd), layer)
    if k not in _PP:
        ps = pcbnew.SHAPE_POLY_SET()
        pd.TransformShapeToPolygon(ps, layer, 0, 5000, pcbnew.ERROR_INSIDE)
        _PP[k] = [np.array([(ps.Outline(i).CPoint(j).x / 1e6, ps.Outline(i).CPoint(j).y / 1e6) for j in range(ps.Outline(i).PointCount())])
                  for i in range(ps.OutlineCount())]
    return _PP[k]


def _poly_dist(outs, pts):
    """smallest distance from the points to the filled outlines (0 inside)."""
    best = np.full(len(pts), 1e9)
    for O in outs:
        A, B = O, np.roll(O, -1, axis=0)
        AB = B - A
        L2 = np.maximum((AB ** 2).sum(1), 1e-18)
        t = np.clip(((pts[:, None, :] - A[None]) * AB[None]).sum(2) / L2[None], 0, 1)
        dv = pts[:, None, :] - (A[None] + t[..., None] * AB[None])
        d = np.hypot(dv[..., 0], dv[..., 1]).min(1)
        x, y = pts[:, 0:1], pts[:, 1:2]
        dy = np.where(B[None, :, 1] == A[None, :, 1], 1e-18, B[None, :, 1] - A[None, :, 1])
        cr = ((A[None, :, 1] > y) != (B[None, :, 1] > y)) & (x < (B[None, :, 0] - A[None, :, 0]) * (y - A[None, :, 1]) / dy + A[None, :, 0])
        d = np.where(cr.sum(1) % 2 == 1, 0.0, d)
        best = np.minimum(best, d)
    return best


def _cause(pd, layer, pts, w, clr, wmin):
    """why the bbox test stopped: shape (true polygon clears it), width (clears at the board's min width), real."""
    d = float(_poly_dist(_padpoly(pd, layer), pts).min())
'''
s = s[:a] + new + s[c:]
open(p, "w").write(s)
print("ok")
