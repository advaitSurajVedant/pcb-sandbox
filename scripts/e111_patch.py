import re
p='router/bundle_finish/shift.py'
s=open(p).read()
s=s.replace('''def shift_bundle(board, members, d_mm, sign):
    """Move''','''STATS = {"jogged": 0, "shrunk": 0, "skipped": 0}   # E111 counters (BUNDLE_SHIFT_VIAS=1), summed over calls


def _via_hits(board, t, na, ne, vias):
    """Other nets' vias (x, y, radius) closer to segment na-ne than via radius + half width + clearance."""
    nc = board.GetDesignSettings().m_NetSettings.GetEffectiveNetClass(t.GetNetname())
    clr = max((nc.GetClearance() if nc else 0) or 0, board.GetDesignSettings().m_MinClearance, int(0.15 * MM))
    hits = []
    dx, dy = ne.x - na.x, ne.y - na.y
    L2 = dx * dx + dy * dy
    for vx, vy, vr, vnet in vias:
        if vnet == t.GetNetCode():
            continue
        u = 0.0 if L2 == 0 else max(0.0, min(1.0, ((vx - na.x) * dx + (vy - na.y) * dy) / L2))
        px, py = na.x + u * dx, na.y + u * dy
        d = math.hypot(vx - px, vy - py)
        need = vr + t.GetWidth() / 2 + clr
        if d < need:
            hits.append((vx, vy, need, u, px, py, d))
    return hits


def _jog(t, na, ne, hits, vias):
    """Replace na-ne by a bend around the single via in hits; returns the points [na, m1, m2, ne] or None."""
    if len(hits) != 1:
        return None
    vx, vy, need, u, px, py, d = hits[0]
    L = math.hypot(ne.x - na.x, ne.y - na.y)
    if L == 0:
        return None
    ux, uy = (ne.x - na.x) / L, (ne.y - na.y) / L
    side = (vx - px) * -uy + (vy - py) * ux     # which side of the line the via sits on
    sgn = -1.0 if side >= 0 else 1.0           # bend away from it
    push = (need - d) + 0.02 * MM + (d if d > 0 else 0) * 0   # extra offset so the bend clears the via
    off = need + 0.02 * MM - (-side if side < 0 else side) if True else 0
    off = max(off, 0.05 * MM)
    k = need + off                              # 45 degree ramps: along-track run = offset
    cu = u * L
    if cu - k < 0 or cu + k > L:
        return None
    m1 = pcbnew.VECTOR2I(int(na.x + ux * (cu - k) - sgn * 0 ), int(na.y + uy * (cu - k)))
    # bend: ramp out over `off`, run parallel past the via, ramp back
    def pt(s_along, s_off):
        return pcbnew.VECTOR2I(int(na.x + ux * s_along + (-uy) * sgn * s_off), int(na.y + uy * s_along + ux * sgn * s_off))
    r = off
    pts = [na, pt(cu - need - r, 0), pt(cu - need, off), pt(cu + need, off), pt(cu + need + r, 0), ne]
    if pts[1].x == na.x and pts[1].y == na.y:
        pts.pop(1)
    if cu - need - r < 0 or cu + need + r > L:
        return None
    for vx2, vy2, vr2, vn2 in vias:                # the bend must not hit another via either
        if vn2 == t.GetNetCode():
            continue
        for a, b in zip(pts, pts[1:]):
            if _via_hits_pt(t, a, b, vx2, vy2, vr2):
                return None
    return pts


def _via_hits_pt(t, a, b, vx, vy, vr):
    dx, dy = b.x - a.x, b.y - a.y
    L2 = dx * dx + dy * dy
    u = 0.0 if L2 == 0 else max(0.0, min(1.0, ((vx - a.x) * dx + (vy - a.y) * dy) / L2))
    return math.hypot(vx - a.x - u * dx, vy - a.y - u * dy) < vr + t.GetWidth() / 2 + int(0.15 * MM)


def shift_bundle(board, members, d_mm, sign):
    """E111 wrapper: with BUNDLE_SHIFT_VIAS=1 keep the shifted wires clear of other nets' vias (jog, shrink, skip)."""
    if os.environ.get("BUNDLE_SHIFT_VIAS") != "1":
        return _shift(board, members, d_mm, sign, None)
    vias = [(v.GetPosition().x, v.GetPosition().y, v.GetWidth() / 2, v.GetNetCode())
            for v in board.GetTracks() if v.GetClass() == "PCB_VIA"]
    for f in (1.0, 0.75, 0.5, 0.25):
        r = _shift(board, members, d_mm * f, sign, vias, dry=True)
        if r is not None:
            if f < 1.0:
                STATS["shrunk"] += 1
            return _shift(board, members, d_mm * f, sign, vias)
    STATS["skipped"] += 1
    return 0


def _shift(board, members, d_mm, sign, vias_chk, dry=False):
    """Move''')
# resolution point: before applying plan
s=s.replace('''    for t, a, e, a2, e2, fa, fe in plan:
        na = a2 if fa else joint[key(a)]
        ne = e2 if fe else joint[key(e)]
        t.SetStart(na)''','''    jogs = {}
    if vias_chk is not None:
        for t, a, e, a2, e2, fa, fe in plan:
            na = a2 if fa else joint[key(a)]
            ne = e2 if fe else joint[key(e)]
            hits = _via_hits(board, t, na, ne, vias_chk)
            if hits:
                pts = _jog(t, na, ne, hits, vias_chk)
                if pts is None:
                    return None       # caller shrinks the step, else skips
                jogs[t.m_Uuid.AsString()] = pts
        if dry:
            return 0
        STATS["jogged"] += len(jogs)
    for t, a, e, a2, e2, fa, fe in plan:
        na = a2 if fa else joint[key(a)]
        ne = e2 if fe else joint[key(e)]
        if t.m_Uuid.AsString() in jogs:
            pts = jogs[t.m_Uuid.AsString()]
            t.SetStart(pts[0]); t.SetEnd(pts[1])
            for p, q in zip(pts[1:], pts[2:]):
                j = pcbnew.PCB_TRACK(board)
                j.SetStart(p); j.SetEnd(q); j.SetLayer(t.GetLayer()); j.SetWidth(t.GetWidth()); j.SetNet(t.GetNet())
                board.Add(j)
            for p, q, fx in ((a, na, fa), (e, ne, fe)):
                if fx:
                    j = pcbnew.PCB_TRACK(board)
                    j.SetStart(p); j.SetEnd(q); j.SetLayer(t.GetLayer()); j.SetWidth(t.GetWidth()); j.SetNet(t.GetNet())
                    board.Add(j)
            continue
        t.SetStart(na)''')
open(p,'w').write(s)
