"""E483 s1: one centreline per bus net (KK1's polyline offset by +-PITCH), E478's layers and hop places, each net's hop via on its
own lane. Writes data/trunks-e483/<key>.json. No job. Run: python3 scripts/e483_s1.py"""
import json, math, pathlib

R = pathlib.Path('.')
KEY = '1efb10c525127ea8'
KK = ['/Clocks & CRTC/KK0', '/Clocks & CRTC/KK1', '/Clocks & CRTC/KK2']
PITCH = 2.54   # D65 header pin pitch: the three nets start 2.54 mm apart at the D65 end (55.9, 58.4, 61.0)
VIA = 1.0
LN = {'F': 'F.Cu', 'B': 'B.Cu'}
plan = json.load(open(R / 'data/trunks-e477' / (KEY + '.json')))
hops = json.load(open(R / 'runs/builder/e478/s2.json'))['hop_rows']   # s along KK0, xy on KK0, frm, to
first = json.load(open(R / 'runs/builder/e478/s2.json'))['first_layer']
P = {n: [s for s in plan['segments'] if s['net'] == n and s.get('type') == 'fix'] for n in KK}
W = {n: P[n][0]['w'] for n in KK}


def chain(segs):
    segs = list(segs); cur = segs.pop(0); pts = [tuple(cur['a']), tuple(cur['b'])]
    while segs:
        for i, s in enumerate(segs):
            A, B = tuple(s['a']), tuple(s['b']); hit = False
            for end in (0, -1):
                if math.dist(pts[end], A) < 0.05 or math.dist(pts[end], B) < 0.05:
                    nxt = B if math.dist(pts[end], A) < 0.05 else A
                    pts.insert(0, nxt) if end == 0 else pts.append(nxt)
                    segs.pop(i); hit = True; break
            if hit: break
        else: break
    return pts


poly = {n: chain(P[n]) for n in KK}
L0 = poly[KK[0]]
for n in KK:   # orient like KK0's start
    if math.dist(poly[n][0], L0[0]) > math.dist(poly[n][-1], L0[0]): poly[n] = poly[n][::-1]
L0 = poly[KK[0]]
C = poly[KK[1]]   # middle net's own polyline = the lane centre


def dedupe(pts):
    out = [pts[0]]
    for q in pts[1:]:
        if math.dist(q, out[-1]) > 0.05: out.append(q)
    return out


def offset(Pl, d):
    """mitre offset of polyline to its left by d (right if negative); mitre capped at 2d."""
    n = len(Pl); out = []
    nrm = []
    for i in range(1, n):
        dx, dy = Pl[i][0]-Pl[i-1][0], Pl[i][1]-Pl[i-1][1]; L = math.hypot(dx, dy) or 1
        nrm.append((-dy/L, dx/L))
    for i in range(n):
        if i == 0: v = nrm[0]; k = 1
        elif i == n-1: v = nrm[-1]; k = 1
        else:
            a, b = nrm[i-1], nrm[i]; mx, my = a[0]+b[0], a[1]+b[1]; m2 = mx*mx+my*my
            if m2 < 1e-9: v = a; k = 1
            else:
                k = min(2.0/m2, 2.0)   # 1/cos(theta/2) = 2/|a+b|^2 * ... (a+b)/ (|a+b|^2/2)
                v = (mx, my); k = min(2.0/m2, 3.0)
        out.append((Pl[i][0]+d*k*v[0], Pl[i][1]+d*k*v[1]))
    return out


# side: choose the sign so that KK0's offset start lands nearest KK0's real start
sg = 1
c0 = offset(C, PITCH)[0]; c1 = offset(C, -PITCH)[0]
if math.dist(c1, L0[0]) < math.dist(c0, L0[0]): sg = -1
LANE = {}
for k, n in enumerate(KK):
    d = sg * (1 - k) * PITCH if False else None
for k, n in enumerate(KK):
    LANE[n] = offset(C, 0) if k == 1 else offset(C, sg * PITCH * (1 if k == 0 else -1))
# replace first/last vertex by the real pad ends; if lane end differs from the real end, keep both (short dogleg)
for n in KK:
    Pn = LANE[n]; real = poly[n]
    pts = [real[0]] + Pn[1:-1] + [real[-1]]
    LANE[n] = dedupe(pts)


def cumul(Pl):
    c = [0]
    for i in range(1, len(Pl)): c.append(c[-1]+math.dist(Pl[i-1], Pl[i]))
    return c


def nearest(Pl, q):
    best = (1e9, 0, None)
    for i in range(1, len(Pl)):
        A, B = Pl[i-1], Pl[i]; dx, dy = B[0]-A[0], B[1]-A[1]; L2 = dx*dx+dy*dy
        t = 0 if L2 < 1e-12 else max(0, min(1, ((q[0]-A[0])*dx+(q[1]-A[1])*dy)/L2))
        p = (A[0]+t*dx, A[1]+t*dy); d = math.dist(q, p)
        if d < best[0]: best = (d, i, p)
    return best


# hop place per net: the E478 hop spot (on KK0's polyline) projected onto the middle lane gives the row centre; each net's via is on
# its own lane at the point of that lane nearest to the row centre-line (perpendicular through the row centre).
rowc = []
for h in hops:
    d, i, q = nearest(C, tuple(h['xy'])); rowc.append((q, i))
vias = []; newsegs = []; pos = {}
for n in KK:
    Pn = LANE[n]; cs = cumul(Pn); hp = []
    for hi, (h, (q, ci)) in enumerate(zip(hops, rowc)):
        # perpendicular to C at q, intersect with this net's lane: nearest lane point to q + normal*offset
        A, B = C[ci-1], C[ci]; L = math.dist(A, B) or 1; nx, ny = -(B[1]-A[1])/L, (B[0]-A[0])/L
        off = 0 if n == KK[1] else sg * PITCH * (1 if n == KK[0] else -1)
        tgt = (q[0]+off*nx, q[1]+off*ny)
        d, i, p = nearest(Pn, tgt)
        hp.append((cs[i-1]+math.dist(Pn[i-1], p), p, h))
        vias.append(dict(net=n, x=round(p[0], 4), y=round(p[1], 4), dia=VIA, type='fix', hop=h['s'], off_from_target=round(d, 3)))
    hp.sort(key=lambda t: t[0]); arcs = [t[0] for t in hp]
    cur = 'F' if first == 'F.Cu' else 'B'; k = 0
    for i in range(1, len(Pn)):
        a0, a1 = cs[i-1], cs[i]; p0 = Pn[i-1]
        while k < len(arcs) and a0 < arcs[k] < a1 - 1e-6:
            q = hp[k][1]
            if math.dist(p0, q) > 0.01: newsegs.append(dict(net=n, layer=LN[cur], w=W[n], a=[round(p0[0], 4), round(p0[1], 4)], b=[round(q[0], 4), round(q[1], 4)], type='fix'))
            p0 = q; cur = hp[k][2]['to']; k += 1
        if math.dist(p0, Pn[i]) > 0.01: newsegs.append(dict(net=n, layer=LN[cur], w=W[n], a=[round(p0[0], 4), round(p0[1], 4)], b=[round(Pn[i][0], 4), round(Pn[i][1], 4)], type='fix'))
        while k < len(arcs) and abs(arcs[k]-a1) <= 1e-6: cur = hp[k][2]['to']; k += 1
base = [s for s in plan['segments'] if s['net'] not in KK or s.get('type') != 'fix']
plan['segments'] = base + newsegs
plan['vias'] = vias
plan['stats']['e483'] = dict(pitch=PITCH, hops=len(hops), bus_segments=len(newsegs), vias=len(vias))
pathlib.Path('data/trunks-e483').mkdir(exist_ok=True)
json.dump(plan, open('data/trunks-e483/%s.json' % KEY, 'w'))
pathlib.Path('runs/builder/e483').mkdir(parents=True, exist_ok=True)
summ = dict(sign=sg, pitch=PITCH, segs=len(newsegs), vias=len(vias), lane_mm={n[-3:]: round(cumul(LANE[n])[-1], 1) for n in KK},
            max_via_shift=max(v['off_from_target'] for v in vias),
            layers={n[-3:]: sorted({s['layer'] for s in newsegs if s['net'] == n}) for n in KK})
json.dump(summ, open('runs/builder/e483/s1_plan.json', 'w'), indent=1)
print(json.dumps(summ))
