"""E066: shift a whole bundle of parallel wires sideways (keeping their spacing) to free room, on a pcbnew board.

An endpoint of a bundle wire that touches copper outside the bundle (pad, via, other track) stays put (the wire then
leans a little); an endpoint shared with another wire of the bundle moves with it, so the bundle stays connected.
"""
import math
import os

import pcbnew

MM = 1e6


MOVED = set()   # E124: uuids of tracks shifted or created by the shift (dump classifies by it)
STATS = {"jogged": 0, "shrunk": 0, "skipped": 0}   # E111 counters (BUNDLE_SHIFT_VIAS=1), summed over calls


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
    side = (vx - px) * -uy + (vy - py) * ux     # >0: via on the left of the track
    sgn = -1.0 if side >= 0 else 1.0           # bend to the other side
    off = max(need + 0.02 * MM - d, 0.05 * MM)  # sideways offset that clears the via
    cu = u * L

    def pt(s_along, s_off):
        return pcbnew.VECTOR2I(int(na.x + ux * s_along - uy * sgn * s_off), int(na.y + uy * s_along + ux * sgn * s_off))
    r = off                                     # 45 degree ramps: run along = offset
    if cu - need - r < 0 or cu + need + r > L:
        return None
    pts = [na, pt(cu - need - r, 0), pt(cu - need, off), pt(cu + need, off), pt(cu + need + r, 0), ne]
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
    vias = [(v.GetPosition().x, v.GetPosition().y, v.GetWidth(pcbnew.F_Cu) / 2, v.GetNetCode())
            for v in board.GetTracks() if v.GetClass() == "PCB_VIA"]
    for f in (1.0, 0.75, 0.5, 0.25):
        r = _shift(board, members, d_mm * f, sign, vias, dry=True)
        if r is not None:
            if f < 1.0:
                STATS["shrunk"] += 1
            return _shift(board, members, d_mm * f, sign, vias)
    STATS["skipped"] += 1
    return 0


OWNVIA = os.environ.get("BUNDLE_SHIFT_OWNVIA") == "1"
ONE_WIRE = os.environ.get("BUNDLE_ONE_WIRE") == "1"


def _shift(board, members, d_mm, sign, vias_chk, dry=False):
    """Move the tracks whose uuid is in `members` by sign*d_mm along their own left normal. Returns wires moved."""
    ids = set(members)
    trk = {t.m_Uuid.AsString(): t for t in board.GetTracks() if t.GetClass() == "PCB_TRACK"}
    mem = [trk[u] for u in ids if u in trk]
    key = lambda p: (p.x, p.y)
    ends = {}
    for t in mem:
        for p in (t.GetStart(), t.GetEnd()):
            ends.setdefault(key(p), []).append(t)
    carry = os.environ.get("BUNDLE_VIAS") == "1"   # E067 step 3: vias and short wires travel with the bundle
    vias = {key(t.GetPosition()): t for t in board.GetTracks() if t.GetClass() == "PCB_VIA"} if carry else {}
    padk = set(key(pd.GetPosition()) for fp in board.GetFootprints() for pd in fp.Pads())
    outside = set()
    for t in board.GetTracks():
        if t.m_Uuid.AsString() in ids:
            continue
        for p in ((t.GetPosition(),) if t.GetClass() == "PCB_VIA" else (t.GetStart(), t.GetEnd())):
            if key(p) in vias and key(p) not in padk:
                continue   # a via (and the wires on its other layer) moves with the bundle
            outside.add(key(p))
    outside |= padk
    plan = []
    for t in mem:
        a, e = pcbnew.VECTOR2I(t.GetStart().x, t.GetStart().y), pcbnew.VECTOR2I(t.GetEnd().x, t.GetEnd().y)
        L = math.hypot(e.x - a.x, e.y - a.y)
        fixed_a, fixed_e = key(a) in outside or len(ends[key(a)]) < 2, key(e) in outside or len(ends[key(e)]) < 2
        if L < 3 * d_mm * MM and not (carry and not fixed_a and not fixed_e and L > 0):
            continue
        ux, uy = (e.x - a.x) / L, (e.y - a.y) / L
        nx, ny = -uy, ux
        off = sign * d_mm * MM
        fa = key(a) in outside or len(ends[key(a)]) < 2   # fixed ends get a 45 degree jog instead of moving
        fe = key(e) in outside or len(ends[key(e)]) < 2
        a2 = pcbnew.VECTOR2I(int(a.x + nx * off + (ux * abs(off) if fa else 0)), int(a.y + ny * off + (uy * abs(off) if fa else 0)))
        e2 = pcbnew.VECTOR2I(int(e.x + nx * off - (ux * abs(off) if fe else 0)), int(e.y + ny * off - (uy * abs(off) if fe else 0)))
        plan.append((t, a, e, a2, e2, fa, fe))
    joint = {}   # a joint shared by several bundle wires moves once, so it stays one point
    for t, a, e, a2, e2, fa, fe in plan:
        for p, q, fx in ((a, a2, fa), (e, e2, fe)):
            if not fx and key(p) not in joint:
                joint[key(p)] = q
    if carry:
        moved_to = {}
        for k0, q in joint.items():
            if k0 in vias:
                moved_to[k0] = q
        for t0 in board.GetTracks():
            if t0.m_Uuid.AsString() in ids:
                continue
            if t0.GetClass() == "PCB_VIA":
                if key(t0.GetPosition()) in moved_to:
                    t0.SetPosition(moved_to[key(t0.GetPosition())])
            else:
                if key(t0.GetStart()) in moved_to:
                    t0.SetStart(moved_to[key(t0.GetStart())])
                if key(t0.GetEnd()) in moved_to:
                    t0.SetEnd(moved_to[key(t0.GetEnd())])
    jogs = {}
    if vias_chk is not None:
        for t, a, e, a2, e2, fa, fe in plan:
            na = a2 if fa else joint[key(a)]
            ne = e2 if fe else joint[key(e)]
            if OWNVIA:   # E124: the connectors from a fixed end to the shifted end face the same via test
                for p0, q0, fx in ((a, na, fa), (e, ne, fe)):
                    if fx and _via_hits(board, t, p0, q0, vias_chk):
                        return None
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
        MOVED.add(t.m_Uuid.AsString())
        if t.m_Uuid.AsString() in jogs:
            pts = jogs[t.m_Uuid.AsString()]
            t.SetStart(pts[0]); t.SetEnd(pts[1])
            for p, q in zip(pts[1:], pts[2:]):
                j = pcbnew.PCB_TRACK(board)
                j.SetStart(p); j.SetEnd(q); j.SetLayer(t.GetLayer()); j.SetWidth(t.GetWidth()); j.SetNet(t.GetNet())
                board.Add(j); MOVED.add(j.m_Uuid.AsString())
            for p, q, fx in ((a, na, fa), (e, ne, fe)):
                if fx:
                    j = pcbnew.PCB_TRACK(board)
                    j.SetStart(p); j.SetEnd(q); j.SetLayer(t.GetLayer()); j.SetWidth(t.GetWidth()); j.SetNet(t.GetNet())
                    board.Add(j); MOVED.add(j.m_Uuid.AsString())
            continue
        t.SetStart(na)
        t.SetEnd(ne)
        for p, q, fx in ((a, na, fa), (e, ne, fe)):
            if fx:
                j = pcbnew.PCB_TRACK(board)
                j.SetStart(p)
                j.SetEnd(q)
                j.SetLayer(t.GetLayer())
                j.SetWidth(t.GetWidth())
                j.SetNet(t.GetNet())
                board.Add(j); MOVED.add(j.m_Uuid.AsString())
    return len(plan)
