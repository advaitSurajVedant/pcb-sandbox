"""E443: at the karabas-nano wires-class opens with >=2 trunk blockers (v65 own run), what ours and the designer do.
Writes runs/builder/e443/s1.md and rows.json. Heuristic classes A-E (see s1.md header). Informational, one run."""
import json, math, heapq, importlib.util, collections, os, pathlib
os.makedirs('runs/builder/e443', exist_ok=True)
spec = importlib.util.spec_from_file_location('a', 'tools/autopsy.py')
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)
B = 'karabas-nano_karabas-nano-revB'
wd = 'runs/builder/e398/s2/work/' + B
RAW = 'runs/fixtures/%s/raw.kicad_pcb' % B
d = A.autopsy(wd + '/routed.kicad_pcb', wd + '/input.kicad_pcb')
plan = json.load(open('data/trunks/c82febb9497cd46e.json'))
tr = {s['net'] for s in plan['segments']}
ours = A.parse_board(pathlib.Path(wd + '/routed.kicad_pcb'))
des = A.parse_board(pathlib.Path(RAW))
import re
# old KiCad names an inverted net /~INT, the input has /~{INT}
des['nets'] = [n if '{' in n else re.sub(r'~([A-Za-z0-9_]+)', r'~{\1}', n) for n in des['nets']]
LN = ours.get('copper') or ['F.Cu', 'B.Cu']


def inter(s, t):
    c = lambda a, b, p: (p[1] - a[1]) * (b[0] - a[0]) - (b[1] - a[1]) * (p[0] - a[0])
    a, b = s
    p, q = t
    return c(a, b, p) * c(a, b, q) < 0 and c(p, q, a) * c(p, q, b) < 0


def pd(p, s):
    a, b = s
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def xp(s, t):
    (x1, y1), (x2, y2) = s
    (x3, y3), (x4, y4) = t
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    u = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
    return (x1 + u * (x2 - x1), y1 + u * (y2 - y1))


def trk(b):
    return [((t[0], t[1]), (t[2], t[3]), t[5], b['nets'][t[6]]) for t in b['tracks']]


def vias(b):
    return [((v[0], v[1]), b['nets'][v[4]]) for v in b['vias']]


OT, DT, OV, DV = trk(ours), trk(des), vias(ours), vias(des)


def key(p):
    return (round(p[0], 2), round(p[1], 2))


def path_in_designer(net, a, b):
    adj = collections.defaultdict(list)
    for (p, q, l, n) in DT:
        if n != net:
            continue
        u, v = (key(p), l), (key(q), l)
        w = math.dist(p, q)
        adj[u].append((v, w, (p, q, l)))
        adj[v].append((u, w, (p, q, l)))
    for (p, n) in DV:
        if n != net:
            continue
        for l1 in range(len(LN)):
            for l2 in range(l1 + 1, len(LN)):
                u, v = (key(p), l1), (key(p), l2)
                adj[u].append((v, 1.0, ('via', p)))
                adj[v].append((u, 1.0, ('via', p)))
    keys = list(adj)
    for p in des['pads']:
        if des['nets'][p[7]] != net:
            continue
        rad = max(p[2], p[3]) / 2 + 0.1
        ns = [k for k in keys if math.dist(k[0], (p[0], p[1])) <= rad and p[6] >> k[1] & 1]
        for i in range(len(ns)):
            for j in range(i + 1, len(ns)):
                adj[ns[i]].append((ns[j], 0.0, ('pad', (p[0], p[1]))))
                adj[ns[j]].append((ns[i], 0.0, ('pad', (p[0], p[1]))))

    def near(pt):
        c = sorted((math.dist(k[0], pt), k) for k in keys)
        return [k for dd, k in c[:8] if dd < 1.2]
    S, T = near(a), set(near(b))
    if not S or not T:
        return None
    dist = {s: 0 for s in S}
    prev = {}
    pq = [(0, s) for s in S]
    end = None
    while pq:
        dd, u = heapq.heappop(pq)
        if dd > dist.get(u, 1e9):
            continue
        if u in T:
            end = u
            break
        for v, w, info in adj[u]:
            if dd + w < dist.get(v, 1e9):
                dist[v] = dd + w
                prev[v] = (u, info)
                heapq.heappush(pq, (dd + w, v))
    if end is None:
        return None
    out = []
    u = end
    while u in prev:
        out.append(prev[u][1])
        u = prev[u][0]
    return out


rows = []
for x in d['list']:
    tb = [n for n in x['blockers'] if n in tr]
    if x.get('class') != 'wires' or len(tb) < 2:
        continue
    net, a, b = x['net'], tuple(x['a']), tuple(x['b'])
    ab = (a, b)
    L = math.dist(a, b)
    r = {'net': net, 'blockers': tb, 'len_mm': round(L, 1)}
    pl = [(tuple(s['a']), tuple(s['b'])) for s in plan['segments'] if s['net'] in tb]
    r['forced'] = any(inter(ab, s) for s in pl)
    lay = {}
    for (p, q, l, n) in OT:
        if n != net and inter(ab, (p, q)):
            lay.setdefault(l, set()).add(n)
    r['ours_cross_layers'] = {LN[l]: {'blockers': len(v & set(tb)), 'other_nets': len(v - set(tb))} for l, v in sorted(lay.items())}
    r['ours_ribbon_layers'] = sorted(LN[l] for l, v in lay.items() if v & set(tb))
    r['ours_other_layer_taken'] = len(lay) >= 2
    r['ours_vias_near_ab'] = sum(1 for (p, n) in OV if n in tb and pd(p, ab) < 2.0)
    pth = path_in_designer(net, a, b)
    if pth is None:
        r['designer'] = 'E'
        r['why'] = 'no designer copper path found between the two pads'
        rows.append(r)
        continue
    segs = [i for i in pth if i[0] not in ('via', 'pad')]
    pv = [i[1] for i in pth if i[0] == 'via']
    plen = sum(math.dist(p, q) for p, q, l in segs)
    r['d_path_mm'] = round(plen, 1)
    r['d_ratio'] = round(plen / L, 2)
    r['d_path_vias'] = len(pv)
    cross = []
    for (p, q, l) in segs:
        for (p2, q2, l2, n2) in DT:
            if n2 in tb and l2 != l and inter((p, q), (p2, q2)):
                cross.append((xp((p, q), (p2, q2)), n2, LN[l], LN[l2]))
    crossed = {c[1] for c in cross}
    r['d_crosses'] = sorted(crossed)
    r['d_crosser_layers'] = sorted({c[2] for c in cross})
    r['d_ribbon_layers_at_cross'] = sorted({c[3] for c in cross})
    dab = {n2 for (p2, q2, l2, n2) in DT if n2 in tb and inter(ab, (p2, q2))}
    r['d_ribbon_on_ab'] = sorted(dab)
    pts = [c[0] for c in cross]
    near_v = lambda vs, c: any(math.dist(v, c) < 3.0 for v in vs)
    pv_near = bool(pts) and any(near_v(pv, c) for c in pts)
    bv = [p for (p, n) in DV if n in tb]
    bv_near = bool(pts) and any(near_v(bv, c) for c in pts)
    r['d_crosser_via_near'] = pv_near
    r['d_ribbon_via_near'] = bv_near
    if pv_near:
        cl, why = 'C', 'crosser vias within 3 mm of a ribbon crossing'
    elif bv_near:
        cl, why = 'B', 'ribbon vias within 3 mm of the crossing'
    elif pts and len(crossed) < len(tb):
        cl, why = 'A', 'crosser meets only %d of %d blockers (gap/ribbon not continuous)' % (len(crossed), len(tb))
    elif not pts and r['d_ratio'] > 1.3:
        cl, why = 'D', 'no ribbon crossing, path %.2fx straight' % r['d_ratio']
    elif not pts:
        cl, why = 'E', 'designer ribbon not in the way' if not dab else 'no crossing found'
    else:
        cl, why = 'E', 'layer-separated: crosser on the layer opposite the ribbon, no via near'
    r['designer'] = cl
    r['why'] = why
    rows.append(r)
json.dump(rows, open('runs/builder/e443/rows.json', 'w'), indent=0)
cnt = collections.Counter(r['designer'] for r in rows)
sep = sum(1 for r in rows if r['designer'] == 'E' and 'layer-separated' in r['why'])
out = ['# E443 s1: what the designer does where our ribbons block crossing nets (karabas-nano revB, v65 own run E398 s2; informational, one run)',
       '%d wires-class opens with >=2 trunk blockers. Designer = runs/fixtures raw.kicad_pcb (pcbench dev). Classes are heuristic, from geometry:' % len(rows),
       'C crosser has a via within 3 mm of where its designer path crosses a blocker wire; B a blocker has a via within 3 mm (ribbon changes layer); A crosser meets fewer blockers than ours does; D no crossing and path >1.3x straight; E other (layer-separated: crosser on the layer opposite the ribbon, no via near).',
       'Forced = straight line between the pads crosses a planned ribbon run. Ours: foreign nets crossing that line per layer.', '',
       '| net | blockers | forced | ours: ribbon layers / other layer also crossed | designer path | class | why |', '|-|-|-|-|-|-|-|']
for r in rows:
    out.append('| %s | %s | %s | %s / %s | %s | %s | %s |' % (
        r['net'], len(r['blockers']), 'yes' if r['forced'] else 'no',
        ','.join(r['ours_ribbon_layers']) or '-', 'yes' if r['ours_other_layer_taken'] else 'no',
        '%s mm, %sx, %s vias' % (r.get('d_path_mm'), r.get('d_ratio'), r.get('d_path_vias')) if 'd_path_mm' in r else '-',
        r['designer'], r['why']))
out += ['', 'Counts: ' + ', '.join('%s=%d' % kv for kv in sorted(cnt.items())) + ' (layer-separated %d of the E)' % sep,
        'Forced: %d of %d. Ours with the other layer also crossed by foreign copper: %d.' % (
            sum(r['forced'] for r in rows), len(rows), sum(r['ours_other_layer_taken'] for r in rows))]
open('runs/builder/e443/s1.md', 'w').write('\n'.join(out) + '\n')
print('\n'.join(out[-3:]))
