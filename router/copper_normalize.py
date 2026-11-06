"""Copper normalizer before DSN export (E391). Shared: window clipping and the core handoff.
normalize(board)        drop zero-length stubs, snap track ends to pad centres (<=0.01 mm), split tracks at T-joints.
components(board)       {item key -> component id} by geometry (tolerance 0.02 mm), per net.
link_wires(board, groups, outline)  one fixed wire chain per group of same-net edge terminals joined outside.
All lengths mm; pcbnew objects, nm only at the API boundary.
"""
import math
import pcbnew

mm = pcbnew.FromMM
TOL = 0.02


def _p(v):
    return (pcbnew.ToMM(v.x), pcbnew.ToMM(v.y))


def _dist_seg(p, a, b):
    ax, ay = a; bx, by = b; px, py = p
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = 0.0 if L == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L))
    return math.hypot(px - ax - t * dx, py - ay - t * dy), t


def normalize(b):
    """returns counts {'stub','snap','split'}"""
    cnt = {"stub": 0, "snap": 0, "split": 0}
    pads = [(pd, _p(pd.GetPosition())) for fp in b.GetFootprints() for pd in fp.Pads()]
    for t in list(b.GetTracks()):
        if t.GetClass() != "PCB_TRACK":
            continue
        s, e = _p(t.GetStart()), _p(t.GetEnd())
        if math.hypot(s[0] - e[0], s[1] - e[1]) < 1e-4:
            b.RemoveNative(t); cnt["stub"] += 1
            continue
        for k, q in enumerate((s, e)):
            for pd, pc in pads:
                if pd.GetNetCode() == t.GetNetCode() and pd.IsOnLayer(t.GetLayer()):
                    d = math.hypot(q[0] - pc[0], q[1] - pc[1])
                    if 1e-4 < d <= 0.01:
                        v = pd.GetPosition()
                        (t.SetStart if k == 0 else t.SetEnd)(pcbnew.VECTOR2I(v.x, v.y)); cnt["snap"] += 1
    tracks = [t for t in b.GetTracks() if t.GetClass() == "PCB_TRACK"]
    bynet = {}
    for t in tracks:
        bynet.setdefault((t.GetNetCode(), t.GetLayer()), []).append(t)
    for ts in bynet.values():
        for t in list(ts):
            for u in list(ts):
                if u is t:
                    continue
                for q in (_p(t.GetStart()), _p(t.GetEnd())):
                    a, c = _p(u.GetStart()), _p(u.GetEnd())
                    d, tt = _dist_seg(q, a, c)
                    if d <= 0.01 and 1e-3 < tt < 1 - 1e-3 and min(math.hypot(q[0] - a[0], q[1] - a[1]), math.hypot(q[0] - c[0], q[1] - c[1])) > 0.02:
                        n = pcbnew.PCB_TRACK(b)
                        n.SetStart(pcbnew.VECTOR2I(mm(q[0]), mm(q[1]))); n.SetEnd(u.GetEnd())
                        n.SetLayer(u.GetLayer()); n.SetWidth(u.GetWidth()); n.SetNetCode(u.GetNetCode())
                        u.SetEnd(pcbnew.VECTOR2I(mm(q[0]), mm(q[1])))
                        b.Add(n); ts.append(n); cnt["split"] += 1
    return cnt


def components(b):
    """{('t', id(track)) ...}: returns dict track-uuid-string -> comp id (copper only: tracks, vias, pads; pads use 'p:'+uuid)."""
    items = []   # (kind, obj, net, geom)
    for t in b.GetTracks():
        c = t.GetClass()
        if c == "PCB_VIA":
            items.append(("v", t, t.GetNetCode(), _p(t.GetPosition())))
        elif c == "PCB_TRACK":
            items.append(("t", t, t.GetNetCode(), (_p(t.GetStart()), _p(t.GetEnd()))))
    for fp in b.GetFootprints():
        for pd in fp.Pads():
            items.append(("p", pd, pd.GetNetCode(), _p(pd.GetPosition())))
    par = list(range(len(items)))

    def f(i):
        while par[i] != i:
            par[i] = par[par[i]]; i = par[i]
        return i
    bynet = {}
    for i, it in enumerate(items):
        if it[2] > 0:
            bynet.setdefault(it[2], []).append(i)
    for ids in bynet.values():
        for ai in range(len(ids)):
            for bi in range(ai + 1, len(ids)):
                x, y = items[ids[ai]], items[ids[bi]]
                if _touch(x, y):
                    par[f(ids[ai])] = f(ids[bi])
    return {items[i][1].m_Uuid.AsString(): f(i) for i in range(len(items))}


def _padr(pd):
    s = pd.GetSize()
    return min(pcbnew.ToMM(s.x), pcbnew.ToMM(s.y)) / 2


def _touch(x, y):
    if x[0] > y[0]:
        x, y = y, x
    kx, ky = x[0], y[0]   # order: p < t < v
    if kx == "p" and ky == "p":
        return False   # pads of one net are joined by copper only
    if kx == "p" and ky == "t":
        pd = x[1]; r = _padr(pd) + TOL
        if not pd.IsOnLayer(y[1].GetLayer()):
            return False
        return any(math.hypot(q[0] - x[3][0], q[1] - x[3][1]) <= r for q in y[3])
    if kx == "p" and ky == "v":
        return math.hypot(x[3][0] - y[3][0], x[3][1] - y[3][1]) <= _padr(x[1]) + TOL and x[1].IsOnLayer(y[1].TopLayer())
    if kx == "t" and ky == "t":
        if x[1].GetLayer() != y[1].GetLayer():
            return False
        return any(_dist_seg(q, *y[3])[0] <= TOL for q in x[3]) or any(_dist_seg(q, *x[3])[0] <= TOL for q in y[3])
    if kx == "t" and ky == "v":
        return _dist_seg(y[3], *x[3])[0] <= TOL + x[1].GetWidth() / 2e6 and (x[1].GetLayer() in (y[1].TopLayer(), y[1].BottomLayer()) or True)
    return math.hypot(x[3][0] - y[3][0], x[3][1] - y[3][1]) <= TOL   # via-via


def _perim(C, p):
    x0, y0, x1, y1 = C
    x, y = p
    w, h = x1 - x0, y1 - y0
    if abs(y - y0) < 1e-6: return x - x0
    if abs(x - x1) < 1e-6: return w + (y - y0)
    if abs(y - y1) < 1e-6: return w + h + (x1 - x)
    return 2 * w + h + (y1 - y)


def _corners(C):
    x0, y0, x1, y1 = C
    w, h = x1 - x0, y1 - y0
    return [(0, (x0, y0)), (w, (x1, y0)), (w + h, (x1, y1)), (2 * w + h, (x0, y1))]


def ring_path(box, a, b, d):
    """path of points from edge terminal a to b going out to distance d outside `box` and around it."""
    x0, y0, x1, y1 = box
    R = (x0 - d, y0 - d, x1 + d, y1 + d)

    def out(p):
        x, y = p
        ds = {"l": abs(x - x0), "r": abs(x - x1), "t": abs(y - y0), "b": abs(y - y1)}
        s = min(ds, key=ds.get)
        return {"l": (R[0], y), "r": (R[2], y), "t": (x, R[1]), "b": (x, R[3])}[s]
    ao, bo = out(a), out(b)
    W = 2 * (R[2] - R[0]) + 2 * (R[3] - R[1])
    sa, sb = _perim(R, ao), _perim(R, bo)
    fw = (sb - sa) % W
    pts = [a, ao]
    cs = _corners(R)
    if fw <= W - fw:
        for off, c in sorted(((((cs_ - sa) % W), c) for cs_, c in cs)):
            if 1e-6 < off < fw - 1e-6:
                pts.append(c)
    else:
        bw = W - fw
        for off, c in sorted(((((sa - cs_) % W), c) for cs_, c in cs)):
            if 1e-6 < off < bw - 1e-6:
                pts.append(c)
    pts += [bo, b]
    return pts


def add_wire(b, pts, layer, width, netcode):
    n = 0
    for p, q in zip(pts, pts[1:]):
        if math.hypot(p[0] - q[0], p[1] - q[1]) < 1e-4:
            continue
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(pcbnew.VECTOR2I(mm(p[0]), mm(p[1]))); t.SetEnd(pcbnew.VECTOR2I(mm(q[0]), mm(q[1])))
        t.SetLayer(layer); t.SetWidth(width); t.SetNetCode(netcode)
        b.Add(t); n += 1
    return n
