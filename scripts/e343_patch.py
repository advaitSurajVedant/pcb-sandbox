"""E343: one-time patch of lane_ribbon_lay.py (pad check in true polygon behind E343_PADFIX=1, cause tags)."""
p = "router/fr_keepout/lane_ribbon_lay.py"
s = open(p).read()
if "E343_PADFIX" in s:
    raise SystemExit("already patched")
helper = '''
E343 = __import__("os").environ.get("E343_PADFIX", "") == "1"   # E343: pad check against the true pad polygon (unset = bounding box as before)
CAUSES = []
WMIN = [0.15]
_PP = {}


def _padpoly(pd, layer):
    k = (id(pd), layer)
    if k not in _PP:
        from shapely.geometry import Polygon
        from shapely.ops import unary_union
        ps = pcbnew.SHAPE_POLY_SET()
        pd.TransformShapeToPolygon(ps, layer, 0, 5000, pcbnew.ERROR_INSIDE)
        polys = []
        for i in range(ps.OutlineCount()):
            o = ps.Outline(i)
            polys.append(Polygon([(o.CPoint(j).x / 1e6, o.CPoint(j).y / 1e6) for j in range(o.PointCount())]).buffer(0))
        _PP[k] = unary_union(polys)
    return _PP[k]


def _cause(pd, layer, pts, w, clr, wmin):
    """why the bbox test stopped: shape (true polygon clears it), width (clears at the board's min width), real."""
    import shapely
    d = float(_padpoly(pd, layer).distance(shapely.points(pts)).min())
    if d >= w / 2 + clr - 0.03:
        return "shape"
    if d >= wmin / 2 + clr - 0.03:
        return "width"
    return "real"
'''
s = s.replace("\nDBG = []\n", helper + "DBG = []\n", 1)
old1 = """            if ((allp[:, 0] > l_) & (allp[:, 0] < r_) & (allp[:, 1] > t_) & (allp[:, 1] < b2)).any():
                DBG.append('pad ' + pd.GetParentFootprint().GetReference() + pd.GetNumber()); _stop('pad', allp, (l_, r_, t_, b2)); return False"""
new1 = """            if ((allp[:, 0] > l_) & (allp[:, 0] < r_) & (allp[:, 1] > t_) & (allp[:, 1] < b2)).any():
                if E343 or E340_LOG:
                    q_ = allp[(allp[:, 0] > l_) & (allp[:, 0] < r_) & (allp[:, 1] > t_) & (allp[:, 1] < b2)]
                    c_ = _cause(pd, layer, q_, w, clr, WMIN[0])
                    if E343 and c_ == "shape":
                        continue
                    if E340_LOG and not DIRECT[0]:
                        CAUSES.append(c_)
                DBG.append('pad ' + pd.GetParentFootprint().GetReference() + pd.GetNumber()); _stop('pad', allp, (l_, r_, t_, b2)); return False"""
assert old1 in s
s = s.replace(old1, new1)
old2 = """                    if ((Sk[:, 0] > l_) & (Sk[:, 0] < r_) & (Sk[:, 1] > t_) & (Sk[:, 1] < b2)).any():
                        DBG.append"""
new2 = """                    if ((Sk[:, 0] > l_) & (Sk[:, 0] < r_) & (Sk[:, 1] > t_) & (Sk[:, 1] < b2)).any():
                        if E343 or E340_LOG:
                            q_ = Sk[(Sk[:, 0] > l_) & (Sk[:, 0] < r_) & (Sk[:, 1] > t_) & (Sk[:, 1] < b2)]
                            c_ = _cause(pd, layer, q_, w, clr, WMIN[0])
                            if E343 and c_ == "shape":
                                continue
                            if E340_LOG and not DIRECT[0]:
                                CAUSES.append(c_)
                        DBG.append"""
assert old2 in s
s = s.replace(old2, new2)
a = "    allpads = list(board.GetPads())\n"
assert a in s
s = s.replace(a, a + "    WMIN[0] = max(tomm(board.GetDesignSettings().m_TrackMinWidth), 0.05)\n", 1)
b = "e340 = dict(stops=len(STOPS),"
assert b in s
s = s.replace(b, "e340 = dict(causes=dict(_c.Counter(CAUSES)), stops=len(STOPS),", 1)
open(p, "w").write(s)
print("ok")
