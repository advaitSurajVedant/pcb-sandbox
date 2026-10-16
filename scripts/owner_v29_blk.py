"""pcbnew helper (/usr/bin/python3): owner_v29_blk.py <kept> <path_board> <net> <clr_mm>
Prints one JSON line: the nets (and layers) whose tracks/vias in <kept> lie within clearance of <net>'s tracks in <path_board>."""
import json
import math
import sys

import pcbnew

kept, pb, net, clr = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
A = pcbnew.LoadBoard(kept)
B = pcbnew.LoadBoard(pb)


def segs(b, only=None, excl=None):
    out = []
    for t in b.GetTracks():
        n = t.GetNetname()
        if only is not None and n != only:
            continue
        if excl is not None and n == excl:
            continue
        if t.GetClass() == "PCB_VIA":
            p = t.GetPosition()
            out.append((n, "via", p.x / 1e6, p.y / 1e6, p.x / 1e6, p.y / 1e6, t.GetWidth() / 1e6))
        elif t.GetClass() == "PCB_TRACK":
            s, e = t.GetStart(), t.GetEnd()
            out.append((n, b.GetLayerName(t.GetLayer()), s.x / 1e6, s.y / 1e6, e.x / 1e6, e.y / 1e6, t.GetWidth() / 1e6))
    return out


def d_pt(px, py, x0, y0, x1, y1):
    dx, dy = x1 - x0, y1 - y0
    L = dx * dx + dy * dy
    u = 0 if L == 0 else max(0, min(1, ((px - x0) * dx + (py - y0) * dy) / L))
    return math.hypot(px - (x0 + u * dx), py - (y0 + u * dy))


path = segs(B, only=net)
other = segs(A, excl=net)
hit = {}
for (n, l, x0, y0, x1, y1, w) in path:
    L = math.hypot(x1 - x0, y1 - y0)
    k = max(1, int(L / 0.1))
    pts = [(x0 + (x1 - x0) * i / k, y0 + (y1 - y0) * i / k) for i in range(k + 1)]
    for (m, ml, a0, b0, a1, b1, mw) in other:
        if ml != l and ml != "via" and l != "via":
            continue
        lim = (w + mw) / 2 + clr
        if any(d_pt(px, py, a0, b0, a1, b1) < lim for px, py in pts):
            hit.setdefault(m, set()).add(ml)
print(json.dumps({"blockers": {k: sorted(v) for k, v in hit.items()}, "path_segs": len(path)}))
