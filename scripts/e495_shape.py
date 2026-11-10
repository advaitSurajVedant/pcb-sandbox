import re, math, collections
R = 'runs/builder/e492/'
def parse(p):
    t = open(p).read()
    res = collections.defaultdict(lambda: dict(layers=collections.Counter(), pieces=0, mm=0.0, vias=0, polys=[]))
    for m in re.finditer(r'\(wire\s*\(path\s+(\S+)\s+([-\d.]+)\s+([-\d. \n\t]+)\)\s*\(net\s+"?([^)"]*?KK[012])"?\)', t):
        l, w, co, n = m.groups(); n = n[-3:]
        c = [float(v) / 1000 for v in co.split()]
        pts = list(zip(c[0::2], c[1::2]))
        r = res[n]; r['layers'][l] += 1; r['pieces'] += len(pts) - 1
        r['mm'] += sum(math.hypot(a[0]-b[0], a[1]-b[1]) for a, b in zip(pts, pts[1:]))
        r['polys'].append((l, pts))
    for m in re.finditer(r'\(via\s+"[^"]*"\s+[-\d.]+\s+[-\d.]+\s*\(net\s+"?([^)"]*?KK[012])"?\)', t):
        res[m.group(1)[-3:]]['vias'] += 1
    return res
def merge(pts, tol=0.01):
    out = [pts[0]]
    for p in pts[1:]:
        if len(out) >= 2:
            a, b = out[-2], out[-1]
            cr = (b[0]-a[0])*(p[1]-a[1]) - (b[1]-a[1])*(p[0]-a[0])
            d = math.hypot(p[0]-a[0], p[1]-a[1]) or 1
            dot = (b[0]-a[0])*(p[0]-b[0]) + (b[1]-a[1])*(p[1]-b[1])
            if abs(cr)/d < tol and dot > 0:
                out[-1] = p; continue
        out.append(p)
    return out
for arm in 'PO':
    r = parse(R + arm + '/fr-work/board.dsn')
    for n in sorted(r):
        v = r[n]
        mp = sum(len(merge(p)) - 1 for _, p in v['polys'])
        print(arm, n, dict(v['layers']), 'vias', v['vias'], 'pieces', v['pieces'], 'wires', len(v['polys']), 'mm', round(v['mm'], 1), 'merged', mp)

def chain(polys):
    adj = collections.defaultdict(list)
    k = lambda p: (round(p[0], 3), round(p[1], 3))
    for i, (_, pts) in enumerate(polys):
        adj[k(pts[0])].append(i); adj[k(pts[-1])].append(i)
    used = set(); chains = []
    for i in range(len(polys)):
        if i in used: continue
        pts = list(polys[i][1]); used.add(i)
        for rev in (0, 1):
            while True:
                nxt = [j for j in adj[k(pts[-1])] if j not in used]
                if not nxt: break
                j = nxt[0]; used.add(j); q = list(polys[j][1])
                if k(q[0]) != k(pts[-1]): q.reverse()
                pts += q[1:]
            pts.reverse()
        chains.append(pts)
    return chains
print('chain-merge O (tol 0.01 / 0.05 mm):')
r = parse(R + 'O/fr-work/board.dsn')
for n in sorted(r):
    ch = chain(r[n]['polys'])
    print(n, 'chains', len(ch), 'merged', sum(len(merge(c)) - 1 for c in ch), sum(len(merge(c, 0.05)) - 1 for c in ch))
