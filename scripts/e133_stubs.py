"""E133: designer escape stubs for bus pads (diagnose only). escape(board, net, P, rowdir) -> dict | None."""
import math

_C = {}


def _load(f):
    if f in _C:
        return _C[f]
    import pcbnew
    b = pcbnew.LoadBoard(f)
    segs, vias = {}, {}
    for t in b.GetTracks():
        if t.GetClass() == "PCB_VIA":
            p = t.GetPosition()
            vias.setdefault(t.GetNetname(), []).append((p.x / 1e6, p.y / 1e6))
        elif t.GetClass() == "PCB_TRACK":
            s, e = t.GetStart(), t.GetEnd()
            segs.setdefault(t.GetNetname(), []).append(((s.x / 1e6, s.y / 1e6), (e.x / 1e6, e.y / 1e6), b.GetLayerName(t.GetLayer())))
    _C[f] = (segs, vias)
    return _C[f]


def escape(f, net, P, rowdir, tol=0.15, off_max=1.5):
    """Walk the designer's copper from pad centre P until a via or the first vertex > off_max off the row line."""
    segs, vias = _load(f)
    S = segs.get(net, [])
    V = vias.get(net, [])
    ux, uy = rowdir

    def off(q):
        return abs((q[0] - P[0]) * -uy + (q[1] - P[1]) * ux)
    starts = []
    for k, (a, b, ly) in enumerate(S):
        for x, y in ((a, b), (b, a)):
            if math.dist(x, P) < tol:
                starts.append((k, y, ly))
    best = None
    for k0, nxt, ly in starts:
        poly, used, cur, via = [P, nxt], {k0}, nxt, None
        for _ in range(40):
            if any(math.dist(v, cur) < 0.05 for v in V):
                via = cur
                break
            if off(cur) > off_max:
                break
            step = None
            for k, (a, b, l2) in enumerate(S):
                if k in used or l2 != ly:
                    continue
                for x, y in ((a, b), (b, a)):
                    if math.dist(x, cur) < 0.02:
                        step = (k, y)
            if step is None:
                break
            used.add(step[0])
            cur = step[1]
            poly.append(cur)
        r = {"poly": poly, "layer": ly, "via": via}
        n = sum(math.dist(p, q) for p, q in zip(poly, poly[1:]))
        if best is None or (via is not None, -n) > (best[0]["via"] is not None, -best[1]):
            best = (r, n)
    if best:
        return best[0]
    for v in V:
        if math.dist(v, P) < 0.3:
            return {"poly": [P], "layer": None, "via": v}
    return None
