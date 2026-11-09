"""E478 s1: crossings along the Aleste lane, fewest-hop layer stretches, hop-row dry fit. No job.
usage: python3 scripts/e478_s1.py   -> runs/builder/e478/s1.json (prints one JSON summary)"""
import json, sys, math, pathlib, importlib.util
R = pathlib.Path('.')
sp = importlib.util.spec_from_file_location('autopsy', 'tools/autopsy.py'); a = importlib.util.module_from_spec(sp)
sys.modules['autopsy'] = a; sp.loader.exec_module(a)
O = R / 'runs/builder/e478'; O.mkdir(parents=True, exist_ok=True)
W = R / 'runs/builder/e477/s4/work/A-aleste'
KK = ['/Clocks & CRTC/KK0', '/Clocks & CRTC/KK1', '/Clocks & CRTC/KK2']
CROSS = 0.6
plan = json.load(open('data/trunks-e477/1efb10c525127ea8.json'))
P = {n: [s for s in plan['segments'] if s['net'] == n and s.get('type') == 'fix'] for n in KK}
print({n: len(v) for n, v in P.items()}, file=sys.stderr)


def chain(segs):
    segs = list(segs); cur = segs.pop(0); pts = [tuple(cur['a']), tuple(cur['b'])]
    while segs:
        for i, s in enumerate(segs):
            A, B = tuple(s['a']), tuple(s['b'])
            for end in (0, -1):
                if math.dist(pts[end], A) < 0.05 or math.dist(pts[end], B) < 0.05:
                    nxt = B if math.dist(pts[end], A) < 0.05 else A
                    if end == 0: pts.insert(0, nxt)
                    else: pts.append(nxt)
                    segs.pop(i); break
            else: continue
            break
        else: break
    return pts, len(segs)


poly = {}
for n in KK:
    poly[n], left = chain(P[n]); print(n, len(poly[n]), 'left', left, file=sys.stderr)
L0 = poly[KK[0]]
cum = [0]
for i in range(1, len(L0)): cum.append(cum[-1] + math.dist(L0[i-1], L0[i]))
TOT = cum[-1]


def project(p):
    best = (1e9, 0, None)
    for i in range(1, len(L0)):
        A, B = L0[i-1], L0[i]; dx, dy = B[0]-A[0], B[1]-A[1]; L2 = dx*dx+dy*dy
        t = 0 if L2 < 1e-12 else max(0, min(1, ((p[0]-A[0])*dx+(p[1]-A[1])*dy)/L2))
        q = (A[0]+t*dx, A[1]+t*dy); d = math.dist(p, q)
        if d < best[0]: best = (d, cum[i-1]+t*math.sqrt(L2), (dx, dy))
    return best


def segdist(s, t):
    def ccw(a_, b, c): return (c[1]-a_[1])*(b[0]-a_[0]) > (b[1]-a_[1])*(c[0]-a_[0])
    A, B, C, D = s[:2], s[2:4], t[:2], t[2:4]
    if ccw(A, C, D) != ccw(B, C, D) and ccw(A, B, C) != ccw(A, B, D): return 0.0
    def pd(p, q0, q1):
        dx, dy = q1[0]-q0[0], q1[1]-q0[1]; L2 = dx*dx+dy*dy
        tt = 0 if L2 < 1e-12 else max(0, min(1, ((p[0]-q0[0])*dx+(p[1]-q0[1])*dy)/L2))
        return math.hypot(p[0]-q0[0]-tt*dx, p[1]-q0[1]-tt*dy)
    return min(pd(A, C, D), pd(B, C, D), pd(C, A, B), pd(D, A, B))


lane = [(*s['a'], *s['b']) for n in KK for s in P[n]]
b = a.parse_board(W / 'routed.kicad_pcb')
bi = a.parse_board(W / 'input.kicad_pcb')
LAY = {0: 'F', 1: 'B'}
events = []  # (s, net, layer)
for tr in b['tracks']:
    nm = b['nets'][tr[6]]
    if not nm or nm in KK: continue
    seg = tr[:4]
    if any(segdist(seg, l) <= CROSS for l in lane):
        mid = ((seg[0]+seg[2])/2, (seg[1]+seg[3])/2)
        d, s, _ = project(mid)
        events.append((round(s, 1), nm, tr[5]))
# merge: same net same layer within 3 mm along lane = one crossing
events.sort(); ev = []
for e in events:
    if ev and ev[-1][1] == e[1] and ev[-1][2] == e[2] and e[0]-ev[-1][0] < 3: continue
    ev.append(e)
ev.sort()
N = len(ev)
nF = sum(1 for e in ev if e[2] == 0); nB = N-nF
# a crosser on layer L is free if bus is on the other layer
cov = lambda busL, e: e[2] != busL
allF = sum(cov(0, e) for e in ev); allB = sum(cov(1, e) for e in ev)
# DP: best[h][layer] after each event, h hops
H = 14
NEG = -1
best = [[NEG, NEG] for _ in range(H+1)]
back = []
for L in (0, 1): best[0][L] = 0
st = []
for i, e in enumerate(ev):
    nb = [[NEG, NEG] for _ in range(H+1)]; bk = [[None, None] for _ in range(H+1)]
    for h in range(H+1):
        for L in (0, 1):
            cand = []
            if best[h][L] >= 0: cand.append((best[h][L], (h, L)))
            if h > 0 and best[h-1][1-L] >= 0: cand.append((best[h-1][1-L], (h-1, 1-L)))
            if cand:
                v, fr = max(cand); nb[h][L] = v + (1 if cov(L, e) else 0); bk[h][L] = fr
    best = nb; back.append(bk)
need = math.ceil(0.8*N)
tab = {h: max(best[h]) for h in range(H+1)}
hmin = next((h for h in range(H+1) if tab[h] >= need), None)
plan_hops = []
HUSE = hmin if hmin is not None else 8
if True:
    h = HUSE; L = max((0, 1), key=lambda l: best[h][l]); seq = [L]*N
    for i in range(N-1, -1, -1):
        seq[i] = L; fr = back[i][h][L]; h, L = fr
    # hops where seq changes
    for i in range(1, N):
        if seq[i] != seq[i-1]: plan_hops.append((i, ev[i-1][0], ev[i][0], seq[i-1], seq[i]))
    stretches = []
    st0 = 0
    for i in range(1, N+1):
        if i == N or seq[i] != seq[st0]:
            stretches.append(dict(layer=LAY[seq[st0]], s0=ev[st0][0], s1=ev[i-1][0], crossers=i-st0, free=sum(cov(seq[st0], ev[j]) for j in range(st0, i)))); st0 = i
# dry fit
pp = 2.54
try:
    bs = a.find_bundles(bi, str(W / 'input.kicad_pcb'), a.ratsnest(bi, max_pads=5000))
    g = max([y for y in bs if {y['a'], y['b']} == {'D65', 'D79'}], key=lambda y: len(y['nets']))
    pp = min(g['pitch_a'], g['pitch_b'])
except Exception as ex: print('pitch fallback', ex, file=sys.stderr)
VIA, CLR, HOLE = 1.0, 0.2, 0.25
busnets = {i for i, n in enumerate(b['nets']) if n in KK}
pads = [p for p in bi['pads'] if p[7] not in busnets or True]
bus_ni = {i for i, n in enumerate(bi['nets']) if n in KK}
edges = bi['edges']


def rect_d(px, py, p):
    dx = max(abs(px-p[0])-p[2]/2, 0); dy = max(abs(py-p[1])-p[3]/2, 0)
    return math.hypot(dx, dy)


def point_at(s):
    for i in range(1, len(cum)):
        if cum[i] >= s:
            t = (s-cum[i-1])/max(cum[i]-cum[i-1], 1e-9); A, B = L0[i-1], L0[i]
            return (A[0]+t*(B[0]-A[0]), A[1]+t*(B[1]-A[1])), (B[0]-A[0], B[1]-A[1])
    return L0[-1], (1, 0)


def edge_d(x, y):
    m = 1e9
    for e in edges:
        for k in range(0, len(e)-2, 2):
            dx, dy = e[k+2]-e[k], e[k+3]-e[k+1]; L2 = dx*dx+dy*dy
            t = 0 if L2 < 1e-12 else max(0, min(1, ((x-e[k])*dx+(y-e[k+1])*dy)/L2))
            m = min(m, math.hypot(x-e[k]-t*dx, y-e[k+1]-t*dy))
    return m


def fits(s):
    (x, y), (dx, dy) = point_at(s); n = math.hypot(dx, dy) or 1; nx, ny = -dy/n, dx/n
    why = []
    for k in (-1, 0, 1):
        vx, vy = x+k*pp*nx, y+k*pp*ny
        for p in bi['pads']:
            if p[7] in bus_ni and False: continue
            if abs(p[0]-vx) > 6 or abs(p[1]-vy) > 6: continue
            d = rect_d(vx, vy, p)
            need_ = VIA/2 + (CLR if p[7] not in bus_ni else 0)
            if d < need_ - 1e-6: why.append(('pad', round(d, 2))); break
        if edge_d(vx, vy) < VIA/2 + 0.3: why.append(('edge',))
    # via-to-via spacing
    if pp < VIA + CLR: why.append(('pitch', pp))
    return not why, why


fit = []
for (i, s0, s1, l0, l1) in plan_hops:
    ok = None; first = None
    for k in range(0, int((s1-s0)/0.25)+1):
        s = s0 + k*0.25 + 0.0
        if s > s1: break
        f, w = fits(s)
        if first is None: first = w
        if f: ok = round(s, 2); break
    fit.append(dict(gap=(s0, s1), fits_at=ok, fail=None if ok else first))
hops = len(plan_hops)
out = dict(lane_mm=round(TOT, 1), pitch=pp, crossings=N, on_F=nF, on_B=nB, crossing_nets=len({e[1] for e in ev}),
           cover=dict(allF=allF, allB=allB, E477_split=0, per_stretch=tab.get(hmin) if hmin is not None else None),
           need80=need, hops_by_h=tab, hmin=hmin, stretches=stretches, hused=HUSE, cover_at_used=tab[HUSE], pct_at_used=round(100*tab[HUSE]/N,1), hop_fit=fit,
           ceiling_pair_mm=round(2*(TOT-hops*3*0.5), 0) if True else None,
           events=[(e[0], e[1], LAY[e[2]]) for e in ev])
json.dump(out, open(O / 's1.json', 'w'), indent=1)
print(json.dumps({k: v for k, v in out.items() if k not in ('events', 'hop_fit', 'stretches')}))
print(json.dumps(fit)[:900]); print(json.dumps(out['stretches'])[:700])
