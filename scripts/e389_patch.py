p='router/fr_keepout/snap_ends.py'
s=open(p).read()
new='''
_WRE = r'(\\(wire \\(path )(\\S+) ([\\d.]+)\\s+([-\\d.\\s]+?)\\)\\s*\\(net ' + _NET + r'\\)((?:\\s*\\(type \\w+\\))?)\\)'


def split_tjunctions(text, tol_um=25.0):
    """A wire end that lands within tol_um of the body of another same-net wire on its layer (no shared vertex) is moved onto
    that body and the body gets a vertex there, so the DSN shows the join KiCad sees. -> (text, n_joined)."""
    ms = list(re.finditer(_WRE, text))
    W = []
    for m in ms:
        v = [float(a) for a in m.group(4).split()]
        W.append([m.group(5).strip('"'), m.group(2), [(v[i], v[i + 1]) for i in range(0, len(v) - 1, 2)]])
    n = 0
    for i, (nn, ly, pts) in enumerate(W):
        if len(pts) < 2:
            continue
        for e in (0, len(pts) - 1):
            x, y = pts[e]
            if any(j != i and nn2 == nn and ly2 == ly and any(math.hypot(x - a, y - b) <= 1.0 for a, b in p2)
                   for j, (nn2, ly2, p2) in enumerate(W)):
                continue  # already shares a vertex
            if any(j != i and nn2 == nn and ly2 == ly and any(math.hypot(x - a, y - b) <= 1.0 for a, b in p2)
                   for j, (nn2, ly2, p2) in enumerate(W)):
                continue
            best = None
            for j, (nn2, ly2, p2) in enumerate(W):
                if j == i or nn2 != nn or ly2 != ly:
                    continue
                for k in range(len(p2) - 1):
                    a, b = p2[k], p2[k + 1]
                    dx, dy = b[0] - a[0], b[1] - a[1]
                    ll = dx * dx + dy * dy
                    if ll == 0:
                        continue
                    u = ((x - a[0]) * dx + (y - a[1]) * dy) / ll
                    if not 0.0 < u < 1.0:
                        continue
                    q = (a[0] + u * dx, a[1] + u * dy)
                    d = math.hypot(x - q[0], y - q[1])
                    if d <= tol_um and (best is None or d < best[0]):
                        best = (d, j, k, q)
            if best:
                _, j, k, q = best
                W[j][2].insert(k + 1, q)
                pts[e] = q
                n += 1
    it = iter(W)

    def rep(m):
        nn, ly, pts = next(it)
        return m.group(1) + m.group(2) + " " + m.group(3) + "  " + " ".join("%.1f %.1f" % q for q in pts) + ")(net " + m.group(5) + ")" + m.group(6) + ")"
    return re.sub(_WRE, rep, text), n

'''
s=s.replace("\ndef snap_dsn(text, tol_um=10.0):\n    pads, vias = _pads(text)", new+"\ndef snap_dsn(text, tol_um=10.0):\n    text, tj = split_tjunctions(text)\n    pads, vias = _pads(text)")
s=s.replace('"cut_points": 0}','"cut_points": 0, "tjunctions": tj}')
open(p,'w').write(s)
