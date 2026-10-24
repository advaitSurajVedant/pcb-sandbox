"""E066: shift a whole bundle of parallel wires sideways (keeping their spacing) to free room, on a pcbnew board.

An endpoint of a bundle wire that touches copper outside the bundle (pad, via, other track) stays put (the wire then
leans a little); an endpoint shared with another wire of the bundle moves with it, so the bundle stays connected.
"""
import math

import pcbnew

MM = 1e6


def shift_bundle(board, members, d_mm, sign):
    """Move the tracks whose uuid is in `members` by sign*d_mm along their own left normal. Returns wires moved."""
    ids = set(members)
    trk = {t.m_Uuid.AsString(): t for t in board.GetTracks() if t.GetClass() == "PCB_TRACK"}
    mem = [trk[u] for u in ids if u in trk]
    key = lambda p: (p.x, p.y)
    ends = {}
    for t in mem:
        for p in (t.GetStart(), t.GetEnd()):
            ends.setdefault(key(p), []).append(t)
    outside = set()
    for t in board.GetTracks():
        if t.m_Uuid.AsString() in ids:
            continue
        for p in ((t.GetPosition(),) if t.GetClass() == "PCB_VIA" else (t.GetStart(), t.GetEnd())):
            outside.add(key(p))
    for fp in board.GetFootprints():
        for pd in fp.Pads():
            outside.add(key(pd.GetPosition()))
    plan = []
    for t in mem:
        a, e = pcbnew.VECTOR2I(t.GetStart().x, t.GetStart().y), pcbnew.VECTOR2I(t.GetEnd().x, t.GetEnd().y)
        L = math.hypot(e.x - a.x, e.y - a.y)
        if L < 3 * d_mm * MM:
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
    for t, a, e, a2, e2, fa, fe in plan:
        na = a2 if fa else joint[key(a)]
        ne = e2 if fe else joint[key(e)]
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
                board.Add(j)
    return len(plan)
