"""E503 informational: P8000 wires-cause opens, blockers' vias v designer's. No router run."""
import json, glob, math, collections
import pcbnew

A = glob.glob('runs/autopsy/fr-keepout@v63-e14-c2/dev-v2-rs2/*P8000*.json')[0]
d = json.load(open(A))


def load(p):
    b = pcbnew.LoadBoard(p)
    T = collections.defaultdict(list)
    V = collections.defaultdict(list)
    for t in b.GetTracks():
        n = t.GetNetname()
        if t.GetClass() == 'PCB_VIA':
            q = t.GetPosition()
            V[n].append((q.x / 1e6, q.y / 1e6))
        else:
            s, e = t.GetStart(), t.GetEnd()
            T[n].append((s.x / 1e6, s.y / 1e6, e.x / 1e6, e.y / 1e6, t.GetLayerName(), t.GetWidth() / 1e6))
    return T, V


OT, OV = load(d['routed'])
DT, DV = load(d['designer'])


def L(T, n):
    return sum(math.hypot(a - c, b - e) for a, b, c, e, *_ in T.get(n, []))


def pd(px, py, s):
    a, b, c, e = s[:4]
    dx, dy = c - a, e - b
    q = dx * dx + dy * dy
    t = 0 if q == 0 else max(0, min(1, ((px - a) * dx + (py - b) * dy) / q))
    return math.hypot(px - a - t * dx, py - b - t * dy)


def o3(p, q, r):
    return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])


def sd(s1, s2):
    p1, p2, p3, p4 = s1[:2], s1[2:4], s2[:2], s2[2:4]
    if o3(p1, p2, p3) * o3(p1, p2, p4) < 0 and o3(p3, p4, p1) * o3(p3, p4, p2) < 0:
        return 0
    return min(pd(*p1, s2), pd(*p2, s2), pd(*p3, s1), pd(*p4, s1))


def near(V, n, p, r):
    return any(math.hypot(x - p[0], y - p[1]) <= r for x, y in V.get(n, []))


out = []
tot = collections.Counter()
for o in d['list']:
    line = (*o['a'], *o['b'])
    rows = []
    for n in o['blockers']:
        hits = [s for s in OT.get(n, []) if sd(line, s) <= (s[5] + o['width']) / 2 + 0.15]
        if not hits:
            rows.append({'net': n, 'call': 'NOCROSS'})
            continue
        pts = [((s[0] + s[2]) / 2, (s[1] + s[3]) / 2, s[4]) for s in hits]
        ov, dv = len(OV.get(n, [])), len(DV.get(n, []))
        lo, ld = L(OT, n), L(DT, n)
        hop = any(near(OV, n, p[:2], 2) for p in pts) and not any(near(DV, n, p[:2], 5) for p in pts)
        same = any(pd(p[0], p[1], s) <= 0.5 for p in pts for s in DT.get(n, []) if s[4] == p[2])
        call = 'HOPS' if hop else ('DETOUR' if ld > 0 and lo > 1.3 * ld else ('SAME' if same else 'OTHER'))
        rows.append({'net': n, 'call': call, 'n_hits': len(hits), 'layers': sorted({p[2] for p in pts}),
                     'our_vias': ov, 'des_vias': dv, 'our_len': round(lo, 1), 'des_len': round(ld, 1)})
    cs = [r['call'] for r in rows]
    c = next((x for x in ['HOPS', 'DETOUR', 'SAME', 'OTHER'] if x in cs), 'NOCROSS')
    tot[c] += 1
    out.append({'net': o['net'], 'call': c, 'blockers': rows})

zero = sum(len(OV[n]) for n in OV if len(DV.get(n, [])) == 0)
ex = sum(max(0, len(OV[n]) - len(DV.get(n, []))) for n in OV)
summ = {'totals': dict(tot), 'our_vias': sum(map(len, OV.values())), 'des_vias': sum(map(len, DV.values())),
        'our_vias_on_nets_designer_0': zero, 'excess_vias': ex}
json.dump({'summary': summ, 'opens': out}, open('runs/builder/e503/table.json', 'w'), indent=1)
md = ['# E503 s1 (informational)', '', json.dumps(summ), '', '| open | call | blockers (net:call ov/dv ol/dl) |', '|-|-|-|']
for o in out:
    md.append('| %s | %s | ' % (o['net'], o['call']) + '; '.join(
        '%s:%s' % (r['net'], r['call']) + (' %d/%d %s/%s' % (r['our_vias'], r['des_vias'], r['our_len'], r['des_len']) if 'our_vias' in r else '')
        for r in o['blockers']) + ' |')
open('runs/builder/e503/s1.md', 'w').write('\n'.join(md) + '\n')
print(json.dumps(summ))
