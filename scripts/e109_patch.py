import re
p='router/bundle_finish/lay.py'
s=open(p).read()
s=s.replace('import math\n','import math\nimport os\n',1)
s=s.replace('''    pts = _simplify(path)
    pts[0] = (pa[0], pa[1], pts[0][2])
    pts[-1] = (pb[0], pb[1], pts[-1][2])
''','''    pts = _simplify(path)
    pts[0] = (pa[0], pa[1], pts[0][2])
    pts[-1] = (pb[0], pb[1], pts[-1][2])
    if os.environ.get("BUNDLE_SMOOTH_VIAS") == "1":   # E109: smoothed segments keep clear of other nets' vias
        pts = _guard_vias(board, net, nc, w, pts, path, pa, pb)
''',1)
s=s.replace('def lay(','''def _seg_dist(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = dx * dx + dy * dy
    t = 0.0 if L < 1e-12 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def _guard_vias(board, net, nc, w, pts, path, pa, pb):
    """E109: a segment of the smoothed path that passes another net's via inside (pad radius + track half width +
    clearance) is replaced by the grid cells of the unsmoothed path it came from (pad ends keep the first/last cell)."""
    clr = max((nc.GetClearance() if nc else 0) or 0, board.GetDesignSettings().m_MinClearance) / MM
    vias = [(t.GetPosition().x / MM, t.GetPosition().y / MM, t.GetWidth(pcbnew.F_Cu) / MM / 2)
            for t in board.GetTracks() if t.Type() == pcbnew.PCB_VIA_T and t.GetNetname() != net]
    if not vias:
        return pts
    hw = w / MM / 2

    def bad(a, b):
        if a[2] != b[2]:
            return False
        return any(_seg_dist((vx, vy), a, b) < r + hw + clr - 1e-4 for vx, vy, r in vias)
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        if bad(a, b):
            # raw cells of this span (matched by layer and closeness to the segment)
            for c in path:
                if c[2] == a[2] and _seg_dist(c[:2], a, b) < 1e-3 and math.dist(c[:2], a[:2]) > 1e-6 and math.dist(c[:2], b[:2]) > 1e-6:
                    out.append(c)
        out.append(b)
    return out


def lay(''',1)
open(p,'w').write(s)
