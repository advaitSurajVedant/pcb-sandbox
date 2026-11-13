"""E531 stage 2 (uv run): twin cells for open nets (M1), copy-fit (M2), suite table (M3).
Reads runs/builder/e531/dump/*.json (from e531_dump.py). Writes runs/builder/e531/twins.json."""
import json, glob, math, collections
from shapely.geometry import LineString, Point, box
from shapely.strtree import STRtree

TOL = 0.05
MAXPADS = 6


def rotv(dx, dy, k):
    for _ in range(k):
        dx, dy = -dy, dx
    return dx, dy


def cell(pads_n, k=0):
    """list of (lib,num,rot,side,dx,dy) relative to first pad (sorted by lib,num); k = quarter turns."""
    ps = sorted(pads_n, key=lambda p: (p['lib'], p['num'], p['x'], p['y']))
    x0, y0 = ps[0]['x'], ps[0]['y']
    out = []
    for p in ps:
        dx, dy = rotv(p['x'] - x0, p['y'] - y0, k)
        out.append((p['lib'], p['num'], (p['rot'] + 90 * k) % 360, p['side'], dx, dy))
    return out


def same(a, b):
    if len(a) != len(b):
        return False
    for u, v in zip(a, b):
        if u[:4] != v[:4] or abs(u[4] - v[4]) > TOL or abs(u[5] - v[5]) > TOL:
            return False
    return True


def seg_geom(t):
    return LineString([(t['x1'], t['y1']), (t['x2'], t['y2'])]).buffer(t['w'] / 2, cap_style=1)


def analyse(path):
    D = json.load(open(path))
    clr = D['rules']['clearance']
    edge_m = D['rules'].get('edge_clearance', 0.3)
    pads_by = collections.defaultdict(list)
    for p in D['pads']:
        if p['net']:
            pads_by[p['net']].append(p)
    trk_by = collections.defaultdict(list)
    for t in D['tracks']:
        trk_by[t['net']].append(t)
    via_by = collections.defaultdict(list)
    for v in D['vias']:
        via_by[v['net']].append(v)
    opens = set(D['opens'])
    # copper index: (geom, layers, net)
    items = []
    for p in D['pads']:
        if p['net'] == '':
            pass
        items.append((box(*p['bb']), set(p['layers']), p['net'], 'pad ' + p['ref']))
    for t in D['tracks']:
        items.append((seg_geom(t), {t['layer']}, t['net'], 'trk'))
    for v in D['vias']:
        items.append((Point(v['x'], v['y']).buffer(v['d'] / 2), {'F.Cu', 'B.Cu'}, v['net'], 'via'))
    tree = STRtree([i[0] for i in items])
    el, et, er, eb = D['edge']
    inner = box(el + edge_m, et + edge_m, er - edge_m, eb - edge_m)
    sigs = {n: cell(ps) for n, ps in pads_by.items() if 2 <= len(ps) <= MAXPADS}
    res = []
    for n in sorted(opens):
        ent = dict(net=n, cls=[c for (m, c) in D['open_list'] if m == n][0])
        if n not in sigs:
            ent.update(m1='NO-TWIN', why='global net (%d pads)' % len(pads_by.get(n, [])))
            res.append(ent)
            continue
        s = sigs[n]
        twins = [m for m, sm in sigs.items() if m != n and same(s, sm)]
        clean = [m for m in twins if m not in opens and (trk_by[m] or via_by[m])]
        rot = []
        for k in (1, 2, 3):
            sk = cell(pads_by[n], k)
            rot += [m for m, sm in sigs.items() if m != n and m not in opens and (trk_by[m] or via_by[m]) and same(sk, sm)]
        ent.update(twins=len(twins), clean_twins=len(clean), rot_twins=len(set(rot)))
        if not clean:
            ent['m1'] = 'ROT-ONLY' if rot else 'NO-TWIN'
            res.append(ent)
            continue
        ent['m1'] = 'TWIN'
        best = None
        for m in clean:
            sm = sorted(pads_by[m], key=lambda p: (p['lib'], p['num'], p['x'], p['y']))[0]
            sn = sorted(pads_by[n], key=lambda p: (p['lib'], p['num'], p['x'], p['y']))[0]
            dx, dy = sn['x'] - sm['x'], sn['y'] - sm['y']
            clash = collections.Counter()
            geoms = []
            for t in trk_by[m]:
                t2 = dict(t, x1=t['x1'] + dx, x2=t['x2'] + dx, y1=t['y1'] + dy, y2=t['y2'] + dy)
                geoms.append((seg_geom(t2), {t['layer']}))
            for v in via_by[m]:
                geoms.append((Point(v['x'] + dx, v['y'] + dy).buffer(v['d'] / 2), {'F.Cu', 'B.Cu'}))
            for g, ly in geoms:
                if not inner.contains(g):
                    clash['EDGE'] += 1
                for idx in tree.query(g.buffer(clr)):
                    ig, il, inet, kind = items[idx]
                    if inet == n or not (il & ly):
                        continue
                    if ig.distance(g) < clr - 1e-6:
                        clash[inet or kind] += 1
            if best is None or sum(clash.values()) < sum(best[1].values()):
                best = (m, clash, (round(dx, 2), round(dy, 2)))
            if not clash:
                break
        ent.update(m2='FITS' if not best[1] else 'CLASH', twin=best[0], delta=best[2],
                   clash=dict(best[1].most_common(4)))
        res.append(ent)
    return D['board'], res


allr = {}
for f in sorted(glob.glob('runs/builder/e531/dump/*.json')):
    b, r = analyse(f)
    allr[b] = r
json.dump(allr, open('runs/builder/e531/twins.json', 'w'), indent=1)
tot = collections.Counter()
for b, r in allr.items():
    c = collections.Counter(e['m1'] for e in r)
    fits = sum(1 for e in r if e.get('m2') == 'FITS')
    tot['opens'] += len(r)
    tot['TWIN'] += c['TWIN']
    tot['FITS'] += fits
    print(b[8:40], len(r), dict(c), 'FITS', fits)
print(dict(tot))
