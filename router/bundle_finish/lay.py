"""E066: turn a grid path from Model.solve into real tracks/vias on a pcbnew board (exact net rules, not the worst case)."""
import math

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
    return made
