"""E385 s5 export fix: normalise the DSN wiring before Freerouting reads it.
 - every path becomes 2-point segments; zero-length and duplicate segments are dropped
 - a segment is split where another same-net same-layer segment end (or a via of that net) lies on its inside,
   so every joint is end-to-end (Freerouting's own normalisation hit its iteration limit on nets with 80+ tracks)
usage as module: fix_wiring(text) -> (text, stats)"""
import re, collections

WIRE = re.compile(r'[ \t]*\(wire\s*\(path\s+(\"[^\"]*\"|\S+)\s+([\d.]+)\s+([-\d.\s]+?)\)\s*\(net ("[^"]*"|\S+)\)\s*\(type (\w+)\)\s*\)[ \t]*\n?')
VIA = re.compile(r'\(via\s+("[^"]*"|\S+)\s+(-?[\d.]+)\s+(-?[\d.]+)\s*\)?\s*\(net ("[^"]*"|\S+)\)')


def _on(p, a, b, tol):
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    t = ((p[0] - ax) * dx + (p[1] - ay) * dy) / L2
    if t <= 0 or t >= 1:
        return None
    qx, qy = ax + t * dx, ay + t * dy
    if (p[0] - qx) ** 2 + (p[1] - qy) ** 2 > tol * tol:
        return None
    # not within tol of an end
    if (p[0] - ax) ** 2 + (p[1] - ay) ** 2 <= tol * tol or (p[0] - bx) ** 2 + (p[1] - by) ** 2 <= tol * tol:
        return None
    return t


def fix_wiring(text, tol=1.0):
    i = text.index("(wiring")
    head, wr = text[:i], text[i:]
    segs = collections.defaultdict(list)   # (net, layer, width, type) -> [(a, b)]
    order = []
    n_in = 0
    for m in WIRE.finditer(wr):
        layer, width, pts, net, typ = m.groups()
        v = [float(x) for x in pts.split()]
        P = list(zip(v[0::2], v[1::2]))
        key = (net, layer, width, typ)
        if key not in segs:
            order.append(key)
        for a, b in zip(P, P[1:]):
            n_in += 1
            segs[key].append((a, b))
    vias = collections.defaultdict(list)
    for m in VIA.finditer(wr):
        vias[m.group(4)].append((float(m.group(2)), float(m.group(3))))
    out, st = [], collections.Counter()
    for key in order:
        net, layer, width, typ = key
        S = segs[key]
        same = [s for k in segs if k[0] == net and k[1] == layer for s in segs[k]]
        pts = [e for s in same for e in s] + vias.get(net, [])
        seen = set()
        for a, b in S:
            if abs(a[0] - b[0]) <= tol and abs(a[1] - b[1]) <= tol:
                st["zero"] += 1
                continue
            sp = []
            for p in pts:
                t = _on(p, a, b, tol)
                if t is not None:
                    sp.append((t, p))
            sp.sort()
            chain = [a] + [p for _, p in sp] + [b]
            if len(chain) > 2:
                st["split"] += len(chain) - 2
            for c, d in zip(chain, chain[1:]):
                kk = (min(c, d), max(c, d))
                if kk in seen or (abs(c[0] - d[0]) <= tol and abs(c[1] - d[1]) <= tol):
                    st["dup"] += 1
                    continue
                seen.add(kk)
                out.append(f'    (wire (path {layer} {width}  {c[0]:g} {c[1]:g}  {d[0]:g} {d[1]:g})(net {net})(type {typ}))\n')
    new = WIRE.sub("", wr, count=0)
    j = new.index("(wiring") + len("(wiring")
    new = new[:j] + "\n" + "".join(out) + new[j:]
    st["segs_in"], st["segs_out"] = n_in, len(out)
    return head + new, dict(st)
