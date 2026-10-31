"""E291 3b: lanes.json (63 lanes, mm) vs board.ses new wires (raw Freerouting pass 1): crossings per lane, and whether
the lane is among the dsn's fixed wires (matched by first point)."""
import json, re
d = 'runs/builder/e289/full/srambo/all/fr-work/'
L = json.load(open(d + 'lanes.json'))
dsn = open(d + 'board.dsn').read()
ses = open(d + 'board.ses').read()
dw = []
for m in re.finditer(r"\(wire \(path (\S+) (\d+)\s+([^)]*)\)\s*\(net ([^)]*)\)", dsn):
    v = [float(x) for x in m.group(3).split()]
    dw.append((m.group(1), list(zip(v[0::2], v[1::2]))))
ox = None
# offset: first lane point vs the dsn wire with the same layer and the closest first point
l0 = L[0]
cand = [w for w in dw if w[0] == l0['layer']]
p = l0['pts'][0]
best = min(cand, key=lambda w: abs(w[1][0][0] - (p[0] * 1000 + 3000)) + abs(w[1][0][1] + p[1] * 1000))
print('offset check', best[1][0], p)
ind = 0
for x in L:
    q = x['pts'][0]
    if any(w[0] == x['layer'] and abs(w[1][0][0] - (q[0] * 1000 + 3000)) < 2 and abs(w[1][0][1] + q[1] * 1000) < 2 for w in dw):
        ind += 1
print('lanes.json lanes whose first point is a dsn fixed wire start:', ind, 'of', len(L))
segs = []
for m in re.finditer(r"\(path (\S+) (\d+)\s+([^)]*)\)", ses):
    v = [float(x) / 10 for x in m.group(3).split()]
    segs.append((m.group(1), float(m.group(2)) / 10, list(zip(v[0::2], v[1::2]))))


def sd(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = dx * dx + dy * dy
    t = 0 if n == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / n))
    return ((p[0] - a[0] - t * dx) ** 2 + (p[1] - a[1] - t * dy) ** 2) ** .5


def cr(a, b, c, e):
    o = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return o(a, b, c) * o(a, b, e) < 0 and o(c, e, a) * o(c, e, b) < 0


bad = 0
badl = set()
for i, x in enumerate(L):
    lp = [(q[0] * 1000 + 3000, -q[1] * 1000) for q in x['pts']]
    w2 = x['w'] * 1000
    for (ly, w, pts) in segs:
        if ly != x['layer']:
            continue
        for a in range(len(pts) - 1):
            for b in range(len(lp) - 1):
                c = cr(pts[a], pts[a + 1], lp[b], lp[b + 1]) or min(sd(pts[a], lp[b], lp[b + 1]), sd(pts[a + 1], lp[b], lp[b + 1]), sd(lp[b], pts[a], pts[a + 1]), sd(lp[b + 1], pts[a], pts[a + 1])) < (w + w2) / 2 + 210
                if c:
                    bad += 1
                    badl.add(i)
print('raw pass-1 ses segments clashing with lanes.json lanes:', bad, 'lanes hit:', len(badl))
