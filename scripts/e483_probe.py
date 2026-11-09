import json, math, sys, importlib.util
spec = importlib.util.spec_from_file_location('e478', 'scripts/e478_s2.py')
# reuse chain() only: copy minimal
p = json.load(open('data/trunks-e477/1efb10c525127ea8.json'))
KK = ['/Clocks & CRTC/KK0', '/Clocks & CRTC/KK1', '/Clocks & CRTC/KK2']
def chain(segs):
    segs = list(segs); cur = segs.pop(0); pts = [tuple(cur['a']), tuple(cur['b'])]
    while segs:
        for i, s in enumerate(segs):
            A, B = tuple(s['a']), tuple(s['b'])
            hit = False
            for end in (0, -1):
                if math.dist(pts[end], A) < 0.05 or math.dist(pts[end], B) < 0.05:
                    nxt = B if math.dist(pts[end], A) < 0.05 else A
                    pts.insert(0, nxt) if end == 0 else pts.append(nxt)
                    segs.pop(i); hit = True; break
            if hit: break
        else: break
    return pts
def pd(q, A, B):
    dx, dy = B[0]-A[0], B[1]-A[1]; L2 = dx*dx+dy*dy
    t = 0 if L2 < 1e-12 else max(0, min(1, ((q[0]-A[0])*dx+(q[1]-A[1])*dy)/L2))
    return math.hypot(q[0]-A[0]-t*dx, q[1]-A[1]-t*dy)
poly = {n: chain([s for s in p['segments'] if s['net'] == n and s.get('type') == 'fix']) for n in KK}
for n in KK:
    P = poly[n]; print(n, len(P), [tuple(round(c, 1) for c in q) for q in (P[0], P[-1])], round(sum(math.dist(P[i-1], P[i]) for i in range(1, len(P))), 1))
# distance of each vertex of net m to polyline of net n
def dist_to(q, P): return min(pd(q, P[i-1], P[i]) for i in range(1, len(P)))
for m in KK:
    for n in KK:
        if m < n:
            ds = [dist_to(q, poly[n]) for q in poly[m]]
            print(m[-3:], 'to', n[-3:], 'min/med/max', round(min(ds), 2), round(sorted(ds)[len(ds)//2], 2), round(max(ds), 2))
