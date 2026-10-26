"""E066: turn a grid path from Model.solve into real tracks/vias on a pcbnew board (exact net rules, not the worst case)."""
import math
import os

import pcbnew

MM = 1e6
LAY = (pcbnew.F_Cu, pcbnew.B_Cu)


def _simplify(path):
    """Merge collinear grid steps; path = [(x, y, layer)]. Returns corner list [(x, y, layer)] (layer changes keep both)."""
    out = [path[0]]
    for i in range(1, len(path) - 1):
        a, b, c = out[-1], path[i], path[i + 1]
        if b[2] != a[2] or b[2] != c[2]:
            out.append(b)
            continue
        if abs((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])) > 1e-6:
            out.append(b)
    out.append(path[-1])
    return out


def _seg_dist(p, a, b):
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


LAST_DUMP = []


def _dump(board, net, nc, w, pts, made):
    """E110: every track (laid or moved by the shift) closer to another net's via than pad radius + half width +
    clearance (diagnostic only). where: pad-end = the track touches a pad of its net at an end, else mid."""
    dsm = board.GetDesignSettings().m_MinClearance
    from .shift import MOVED
    new = {id(t) for t in made}
    kind = lambda o: "laid" if id(o) in new else ("shifted" if o.m_Uuid.AsString() in MOVED else "static")
    vias = [(t, t.GetPosition().x / MM, t.GetPosition().y / MM, t.GetWidth(pcbnew.F_Cu) / MM / 2)
            for t in board.GetTracks() if t.Type() == pcbnew.PCB_VIA_T]
    out = []
    for t in board.GetTracks():
        if t.Type() != pcbnew.PCB_TRACE_T:
            continue
        tn = t.GetNetname()
        tc = board.GetDesignSettings().m_NetSettings.GetEffectiveNetClass(tn)
        clr = max((tc.GetClearance() if tc else 0) or 0, dsm) / MM
        a = (t.GetStart().x / MM, t.GetStart().y / MM)
        b = (t.GetEnd().x / MM, t.GetEnd().y / MM)
        hw = t.GetWidth() / MM / 2
        ends = []
        for e in (t.GetStart(), t.GetEnd()):
            ends.append(any(p.GetNetname() == tn and p.HitTest(e) for p in board.GetPads()))
        for v, vx, vy, r in vias:
            if v.GetNetname() == tn:
                continue
            gap = _seg_dist((vx, vy), a, b) - r - hw
            if gap < clr - 1e-4:
                out.append(dict(track_net=tn, laid_by_move=id(t) in new, track_obj=kind(t), via_obj=kind(v), this_net=net, layer=int(t.GetLayer()),
                                seg=[list(a), list(b)], seglen=math.dist(a, b), pad_end=ends,
                                where="pad-end" if any(ends) else "mid", via_net=v.GetNetname(), via_xy=[vx, vy],
                                via_r=r, req=clr, gap=gap, short=clr - gap, via_laid_by_move=id(v) in new))
    LAST_DUMP[:] = out


def lay(board, net, pa, pb, path, width_mm=None, via_mm=None, drill_mm=None):
    """Add copper for `path` from pa to pb (mm). Returns list of created items."""
    ni = board.FindNet(net)
    nc = board.GetDesignSettings().m_NetSettings.GetEffectiveNetClass(net)
    w = int(width_mm * MM) if width_mm else ((nc.GetTrackWidth() if nc else 0) or int(0.2 * MM))
    vd = int(via_mm * MM) if via_mm else (nc.GetViaDiameter() if nc else int(0.6 * MM))
    vdr = int(drill_mm * MM) if drill_mm else (nc.GetViaDrill() if nc else int(0.3 * MM))
    pts = _simplify(path)
    pts[0] = (pa[0], pa[1], pts[0][2])
    pts[-1] = (pb[0], pb[1], pts[-1][2])
    if os.environ.get("BUNDLE_SMOOTH_VIAS") == "1":   # E109: smoothed segments keep clear of other nets' vias
        pts = _guard_vias(board, net, nc, w, pts, path, pa, pb)
    made = []
    P = lambda x, y: pcbnew.VECTOR2I(int(round(x * MM)), int(round(y * MM)))
    for a, b in zip(pts, pts[1:]):
        if a[2] != b[2]:       # layer change at a cell: via there
            v = pcbnew.PCB_VIA(board)
            v.SetPosition(P(b[0], b[1]))
            v.SetNet(ni); v.SetWidth(vd); v.SetDrill(vdr)
            board.Add(v); made.append(v)
        if math.dist(a[:2], b[:2]) < 1e-6:
            continue
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(P(a[0], a[1])); t.SetEnd(P(b[0], b[1]))
        t.SetLayer(LAY[b[2]] if a[2] == b[2] else LAY[a[2]]); t.SetWidth(w); t.SetNet(ni)
        board.Add(t); made.append(t)
    if os.environ.get("BUNDLE_DUMP_REJECTS") == "1":
        _dump(board, net, nc, w, pts, made)
    return made
