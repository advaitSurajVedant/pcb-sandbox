"""E483 s1b: keep ORIGINAL KK0/KK1/KK2 paths (E478 layers, 8 hop places); each hop = one via per net on its own path; move vertices of KK0/KK2
only where a segment/via is closer than clearance to another net, pad, edge or keepout (smallest displacement that clears).
Writes data/trunks-e483c/<key>.json and runs/builder/e483/s1b_plan.json. No job. Run: python3 scripts/e483_s1b.py"""
import json, math, sys, pathlib, importlib.util, collections
R = pathlib.Path(__file__).resolve().parent.parent
src = (R / 'scripts/e483_s1.py').read_text().split('# side:')[0].replace("R = pathlib.Path('.')", "R = pathlib.Path(%r)" % str(R))
exec(compile(src, 'e483_s1_head', 'exec'))   # gives plan, hops, first, P, W, poly, KK, KEY, VIA, LN, dedupe
sp = importlib.util.spec_from_file_location("autopsy", R/"tools/autopsy.py"); ap = importlib.util.module_from_spec(sp); sys.modules["autopsy"] = ap; sp.loader.exec_module(ap)
WK = R/"runs/builder/e478/s3/work/B-aleste"
pro = json.load(open(WK/"input.kicad_pro"))["board"]["design_settings"]["rules"]
CL = 0.2; M = 0.005; CS = CL+M; HC = pro["min_hole_clearance"]; EC = pro["min_copper_edge_clearance"]
KEEP = (220.3, 236.9, 36.17, 42.57)
b = ap.parse_board(WK/"input.kicad_pcb"); nm = b["nets"]
exec(compile("\n".join((R/'scripts/e481_s2.py').read_text().split('\n')[16:52]), 'e481_geo', 'exec'))  # lay, psd, ss, pad_d, seg_pad, cells, edge
MOVE = {KK[0], KK[2]}
_xs = [q[0] for n_ in KK for q in poly[n_]]; _ys = [q[1] for n_ in KK for q in poly[n_]]
_bb = (min(_xs)-10, max(_xs)+10, min(_ys)-10, max(_ys)+10)
edge = [e for e in zip(edge[:-1], edge[1:]) if not (max(e[0][0], e[1][0]) < _bb[0] or min(e[0][0], e[1][0]) > _bb[1] or max(e[0][1], e[1][1]) < _bb[2] or min(e[0][1], e[1][1]) > _bb[3])]
def edge_gap(a, c): return min([ss(a, c, e0, e1) for e0, e1 in edge] or [1e9])


def seg_pad(a, c, pad, w):   # coarse (0.2 mm) sampling; error < margin M
    n = max(1, int(math.dist(a, c)/0.2)); m = 1e9
    for i in range(n+1):
        t = i/n; m = min(m, pad_d((a[0]+t*(c[0]-a[0]), a[1]+t*(c[1]-a[1])), pad))
    return m-w/2


def pads_near(pt, layer):
    for p in near_pads(pt):
        if layer is None or (p[6] & lay(layer)): yield p


def seg_ok_static(a, c, w, net, layer):
    """pads, edge, keepout for segment a-c (layer or None for via)."""
    for p in list(pads_near(a, layer))+list(pads_near(c, layer)):
        if nm[p[7]] == net: continue
        if psd((p[0], p[1]), a, c) > max(p[2], p[3])*0.75+w/2+CS+0.1: continue
        if seg_pad(a, c, p, w) < CS: return False
    if edge_gap(a, c)-w/2 < EC+M: return False
    if layer != 'B.Cu':
        for q in (a, c, ((a[0]+c[0])/2, (a[1]+c[1])/2)):
            if KEEP[0]-w/2-M <= q[0] <= KEEP[1]+w/2+M and KEEP[2]-w/2-M <= q[1] <= KEEP[3]+w/2+M: return False
    return True


# ---- 1. hop vias per net on its own original polyline
def cumul(Pl):
    c = [0]
    for i in range(1, len(Pl)): c.append(c[-1]+math.dist(Pl[i-1], Pl[i]))
    return c


def pt_at(Pl, cs, s):
    for i in range(1, len(Pl)):
        if cs[i] >= s or i == len(Pl)-1:
            t = (s-cs[i-1])/((cs[i]-cs[i-1]) or 1); t = max(0, min(1, t))
            return (Pl[i-1][0]+t*(Pl[i][0]-Pl[i-1][0]), Pl[i-1][1]+t*(Pl[i][1]-Pl[i-1][1]))


def nearest_s(Pl, cs, q):
    best = (1e9, 0)
    for i in range(1, len(Pl)):
        A, B = Pl[i-1], Pl[i]; dx, dy = B[0]-A[0], B[1]-A[1]; L2 = dx*dx+dy*dy
        t = 0 if L2 < 1e-12 else max(0, min(1, ((q[0]-A[0])*dx+(q[1]-A[1])*dy)/L2))
        p = (A[0]+t*dx, A[1]+t*dy); d = math.dist(q, p)
        if d < best[0]: best = (d, cs[i-1]+t*math.dist(A, B))
    return best[1]


origsegs = [(poly[n][i-1], poly[n][i], n) for n in KK for i in range(1, len(poly[n]))]
cum = {n: cumul(poly[n]) for n in KK}
placed = []   # (xy, net)
via_s = {n: [] for n in KK}   # (s, hop)
for h in hops:
    for n in KK:
        s0 = nearest_s(poly[n], cum[n], tuple(h['xy'])); done = None
        for k in range(0, 121):
            for sg_ in ((1, -1) if k else (1,)):
                s = s0+sg_*0.05*k
                if s < 1 or s > cum[n][-1]-1: continue
                q = pt_at(poly[n], cum[n], s)
                if not seg_ok_static(q, q, VIA, n, None): continue
                if any(math.dist(q, p) < 1.5 for p, _ in placed): continue
                if False and any(m != n and m == KK[1] and psd(q, a, c)-VIA/2-W[m]/2 < CS for a, c, m in origsegs): continue
                done = (s, q); break
            if done: break
        if not done: print('NO VIA SPOT', n, h['s']); sys.exit(1)
        placed.append((done[1], n)); via_s[n].append((done[0], h))

# ---- 2. vertex lists with via flags and layers
net_v = {}
for n in KK:
    pts = list(poly[n]); cs = cum[n]; ins = sorted(via_s[n], key=lambda t: t[0])
    verts = [[pts[0][0], pts[0][1], None]]
    vi = 0
    for i in range(1, len(pts)):
        a0, a1 = cs[i-1], cs[i]
        while vi < len(ins) and a0 < ins[vi][0] <= a1+1e-9:
            q = pt_at(pts, cs, ins[vi][0]); verts.append([q[0], q[1], ins[vi][1]['to']]); vi += 1
        if math.dist(verts[-1][:2], pts[i]) > 0.01: verts.append([pts[i][0], pts[i][1], None])
    net_v[n] = verts
# resample properly (keep via flags)
for n in KK:
    verts = net_v[n]; out = [verts[0]]
    for v in verts[1:]:
        p = out[-1]; d = math.dist(p[:2], v[:2]); k = int(d//1.5)
        if k >= 1 and d/(k+1) >= 0.4:
            for j in range(1, k+1):
                t = j/(k+1); out.append([p[0]+t*(v[0]-p[0]), p[1]+t*(v[1]-p[1]), None])
        out.append(v)
    net_v[n] = out
# layer of segment i (between vertex i-1,i)
def layers(n):
    cur = 'F.Cu' if first == 'F.Cu' else 'B.Cu'; L = []
    for i in range(1, len(net_v[n])):
        v = net_v[n][i]
        L.append(cur)
        if v[2]: cur = LN[v[2]]
    return L
LAY = {n: layers(n) for n in KK}
# NB: segment i's layer is set before processing the toggle at its end vertex


def vias_all():
    return [(v[0], v[1], n) for n in KK for v in net_v[n] if v[2]]


NEAR = None


def seg_violations(n, i):
    """true if segment i of net n (vertex i-1 -> i) violates anything."""
    a = tuple(net_v[n][i-1][:2]); c = tuple(net_v[n][i][:2]); l = LAY[n][i-1]; w = W[n]
    if not seg_ok_static(a, c, w, n, l): return True
    for m, j in (NEAR if NEAR is not None else [(m, j) for m in KK if m != n for j in range(1, len(net_v[m]))]):
        if m == n or LAY[m][j-1] != l: continue
        if ss(a, c, tuple(net_v[m][j-1][:2]), tuple(net_v[m][j][:2]))-(w+W[m])/2 < CS: return True
    for x, y, m in VIAS:
        if m != n and psd((x, y), a, c)-VIA/2-w/2 < CS: return True
    return False


def via_violations(n, i):
    q = tuple(net_v[n][i][:2])
    if not seg_ok_static(q, q, VIA, n, None): return True
    for m in KK:
        for j in range(1, len(net_v[m])):
            if m == n and abs(j-i) <= 1: continue
            if m == n: continue
            if psd(q, tuple(net_v[m][j-1][:2]), tuple(net_v[m][j][:2]))-VIA/2-W[m]/2 < CS: return True
    for x, y, m in VIAS:
        if (x, y) != q and math.dist((x, y), q) < 1.5: return True
    return False


def vert_bad(n, i):
    bad = False
    if i >= 1 and seg_violations(n, i): bad = True
    if i+1 < len(net_v[n]) and seg_violations(n, i+1): bad = True
    if net_v[n][i][2] and via_violations(n, i): bad = True
    return bad


def count_bad():
    c = 0
    for n in KK:
        for i in range(1, len(net_v[n])):
            if seg_violations(n, i): c += 1
    return c


VIAS = vias_all()
bad0 = count_bad()
cands = sorted(((dx*0.1, dy*0.1) for dx in range(-30, 31) for dy in range(-30, 31) if dx*dx+dy*dy <= 900), key=lambda t: t[0]**2+t[1]**2)
moved = collections.Counter(); maxd = 0; stuck = set()
for it in range(12):
    nb = 0; stuck.clear()
    for n in (KK[1], KK[2], KK[0]):
        for i in range(1, len(net_v[n])-1):
            if net_v[n][i][2]: continue   # hop vias stay where placed
            if not vert_bad(n, i): continue
            nb += 1
            ox, oy = net_v[n][i][0], net_v[n][i][1]
            if (n, i) in stuck: continue
            NEAR = [(m, j) for m in KK if m != n for j in range(1, len(net_v[m])) if abs(net_v[m][j][0]-ox) < 6 and abs(net_v[m][j][1]-oy) < 6]
            for dx, dy in cands[1:]:
                net_v[n][i][0], net_v[n][i][1] = ox+dx, oy+dy
                if not vert_bad(n, i):
                    moved[n[-3:]] += 1; maxd = max(maxd, math.hypot(dx, dy)); break
            else:
                net_v[n][i][0], net_v[n][i][1] = ox, oy; stuck.add((n, i))
            NEAR = None
    if nb == 0: break
bad1 = count_bad()

# ---- 3. same-net self loops: non-adjacent same-layer segments of one net closer than a width
loops = 0
for n in KK:
    for i in range(1, len(net_v[n])):
        for j in range(i+2, len(net_v[n])):
            if LAY[n][i-1] != LAY[n][j-1]: continue
            if ss(tuple(net_v[n][i-1][:2]), tuple(net_v[n][i][:2]), tuple(net_v[n][j-1][:2]), tuple(net_v[n][j][:2])) < W[n]: loops += 1

# ---- 4. write plan
newsegs = []; vias = []
for n in KK:
    for i in range(1, len(net_v[n])):
        a, c = net_v[n][i-1], net_v[n][i]
        if math.dist(a[:2], c[:2]) > 0.005:
            newsegs.append(dict(net=n, layer=LAY[n][i-1], w=W[n], a=[round(a[0], 4), round(a[1], 4)], b=[round(c[0], 4), round(c[1], 4)], type='fix'))
    for v in net_v[n]:
        if v[2]: vias.append(dict(net=n, x=round(v[0], 4), y=round(v[1], 4), dia=VIA, type='fix', hop=None))
base = [s for s in plan['segments'] if s['net'] not in KK or s.get('type') != 'fix']
plan['segments'] = base+newsegs; plan['vias'] = vias
plan['stats']['e483c'] = dict(vias=len(vias), bus_segments=len(newsegs))
(R/'data/trunks-e483c').mkdir(exist_ok=True)
json.dump(plan, open(R/('data/trunks-e483c/%s.json' % KEY), 'w'))
lens = {n[-3:]: round(sum(math.dist(net_v[n][i-1][:2], net_v[n][i][:2]) for i in range(1, len(net_v[n]))), 1) for n in KK}
summ = dict(bad_segments_before=bad0, bad_segments_after=bad1, moved_vertices=dict(moved), max_move_mm=round(maxd, 2), self_loops=loops, segs=len(newsegs), vias=len(vias), lane_mm=lens,
            orig_mm={n[-3:]: round(cum[n][-1], 1) for n in KK})
json.dump(summ, open(R/'runs/builder/e483/s1b_plan.json', 'w'), indent=1)
print(json.dumps(summ))
