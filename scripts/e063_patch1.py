import re
p='router/learn/routemap/data.py'
s=open(p).read()
# 1. path-restricted target
s=s.replace('''    for k, n, x1, y1, x2, y2, lay in d["tracks"]:
        if n != net:
            continue
        if k == "v":
            for L in (0, 1):
                line(y[L], (x1 - ox) / CELL, (y1 - oy) / CELL, (x1 - ox) / CELL, (y1 - oy) / CELL)
        else:
            L = 0 if lay == "F.Cu" else 1 if lay == "B.Cu" else None
            if L is not None:
                line(y[L], (x1 - ox) / CELL, (y1 - oy) / CELL, (x2 - ox) / CELL, (y2 - oy) / CELL)
''','''    for (u, v) in segs:  # copper on the designer's path a->b: u, v = (layer, x_mm, y_mm)
        if u[0] == v[0]:
            line(y[u[0]], (u[1] - ox) / CELL, (u[2] - oy) / CELL, (v[1] - ox) / CELL, (v[2] - oy) / CELL)
        else:
            for L in (0, 1):
                line(y[L], (u[1] - ox) / CELL, (u[2] - oy) / CELL, (u[1] - ox) / CELL, (u[2] - oy) / CELL)
''')
s=s.replace('def crop_for(d, rows_by_net, a, b, net, ext):','def crop_for(d, segs, a, b, net, ext):')
s=s.replace('''def astar(''','''def copper_path(tracks, pads, a, b, net):
    """Dijkstra over this net's copper from pad a to pad b; returns [((L,x,y),(L,x,y))...] of the path, or None."""
    adj = {}
    pos = {}

    def kk(x, y, L):
        k = (round(x / hardness.Q), round(y / hardness.Q), L)
        pos[k] = (L, x, y)
        return k

    def edge(u, v, w):
        adj.setdefault(u, []).append((v, w))
        adj.setdefault(v, []).append((u, w))

    pts = {0: [], 1: []}
    for k, n, x1, y1, x2, y2, lay in tracks:
        if n != net:
            continue
        if k == "v":
            u, v = kk(x1, y1, 0), kk(x1, y1, 1)
            edge(u, v, 0.0)
            pts[0].append((x1, y1, u))
            pts[1].append((x1, y1, v))
        else:
            L = 0 if lay == "F.Cu" else 1 if lay == "B.Cu" else None
            if L is None:
                continue
            u, v = kk(x1, y1, L), kk(x2, y2, L)
            edge(u, v, math.hypot(x2 - x1, y2 - y1) + 1e-6)
            pts[L].extend([(x1, y1, u), (x2, y2, v)])
    ends = []
    for p in (a, b):
        node = ("pad", p[0], p[1])
        for L, on in ((0, p[6]), (1, p[7])):
            if on:
                for x, y, k in pts[L]:
                    if math.hypot(x - p[3], y - p[4]) <= p[5] + 0.05:
                        edge(node, k, 0.0)
        ends.append(node)
    dist = {ends[0]: 0.0}
    prev = {}
    pq = [(0.0, 0, ends[0])]
    c = 0
    while pq:
        dd, _, u = heapq.heappop(pq)
        if u == ends[1]:
            break
        if dd > dist.get(u, 1e18):
            continue
        for w, wt in adj.get(u, []):
            nd = dd + wt
            if nd < dist.get(w, 1e18):
                dist[w] = nd
                prev[w] = u
                c += 1
                heapq.heappush(pq, (nd, c, w))
    if ends[1] not in prev:
        return None
    out = []
    u = ends[1]
    while u in prev:
        v = prev[u]
        if u in pos and v in pos:
            out.append((pos[v], pos[u]))
        u = v
    return out


def astar(''',1)
s=s.replace('''            ps = hardness.path_stats(d["tracks"], pads, a, b, r["net"])
            if ps is None:
                continue
            c = crop_for(d, None, a, b, r["net"], ext)''','''            segs = copper_path(d["tracks"], pads, a, b, r["net"])
            if not segs:
                continue
            c = crop_for(d, segs, a, b, r["net"], ext)''')
s=s.replace('def routes(x, ends_a, ends_b, probs=None, one_layer=None):','def routes(x, ends_a, ends_b, probs=None):')
s=s.replace('''    for L in (0, 1):
        blk[L] &= ~own''','''    for L in (0, 1):
        blk[L] &= ~own''')
# fold assignment by connection count
s=s.replace('''    folds = {b: i % 4 for i, b in enumerate(boards)}
''','')
s=s.replace('''    X, Y, E, F, B = [], [], [], [], []''','''    X, Y, E, B = [], [], [], []''')
s=s.replace('''            F.append(folds[bid])
''','')
s=s.replace('''    X, Y, E, F = np.array(X), np.array(Y), np.array(E, np.float32), np.array(F)''','''    cnt = {}
    for b in B:
        cnt[b] = cnt.get(b, 0) + 1
    load = [0, 0, 0, 0]
    folds = {}
    for b in sorted(cnt, key=lambda q: -cnt[q]):
        f = load.index(min(load))
        folds[b] = f
        load[f] += cnt[b]
    boards = sorted(cnt)
    F = np.array([folds[b] for b in B])
    X, Y, E = np.array(X), np.array(Y), np.array(E, np.float32)''')
open(p,'w').write(s)
