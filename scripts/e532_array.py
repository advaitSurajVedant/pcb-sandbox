"""E532 (uv run, shapely): lay each cell group from one template; copies v copies, pads, edge; designer measure.
Reads runs/builder/e531/dump/<120ch>.json and runs/builder/e532/designer.json. Writes runs/builder/e532/array.md/json."""
import json, collections, sys
sys.path.insert(0, 'scripts')
from shapely.geometry import LineString, Point, box
from shapely.strtree import STRtree

TOL = 0.05
D = json.load(open('runs/builder/e531/dump/pcbench__kitspace_120-channel-test-board.json'))
DS = json.load(open('runs/builder/e532/designer.json'))
CLR = D['rules']['clearance']; EDGE_M = D['rules']['edge_clearance']


def sig(pads):
    ps = sorted(pads, key=lambda p: (p['lib'], p['num']))
    x0, y0 = ps[0]['x'], ps[0]['y']
    return [(p['lib'], p['num'], p['rot'] % 360, p['side'], p['x'] - x0, p['y'] - y0) for p in ps], (x0, y0)


def same(a, b):
    return len(a) == len(b) and all(u[:4] == v[:4] and abs(u[4] - v[4]) <= TOL and abs(u[5] - v[5]) <= TOL for u, v in zip(a, b))


def build(Dd):
    pb = collections.defaultdict(list)
    for p in Dd['pads']:
        if p['net']:
            pb[p['net']].append(p)
    return pb


pb = build(D)
tb = collections.defaultdict(list); vb = collections.defaultdict(list)
for t in D['tracks']: tb[t['net']].append(t)
for v in D['vias']: vb[v['net']].append(v)
opens = set(D['opens'])
cells = {n: sig(ps) for n, ps in pb.items() if len(ps) == 2}
groups = []
for n, (s, o) in cells.items():
    for g in groups:
        if same(s, cells[g[0]][0]):
            g.append(n); break
    else:
        groups.append([n])
groups = [g for g in groups if len(g) >= 2]


def geoms_of(n, dx, dy):
    out = []
    for t in tb[n]:
        out.append((LineString([(t['x1'] + dx, t['y1'] + dy), (t['x2'] + dx, t['y2'] + dy)]).buffer(t['w'] / 2, cap_style=1), t['layer']))
    for v in vb[n]:
        r = Point(v['x'] + dx, v['y'] + dy).buffer(v['d'] / 2)
        out += [(r, 'F.Cu'), (r, 'B.Cu')]
    return out


# static copper: pads (all nets) -> by net
pad_items = [(box(*p['bb']), set(p['layers']), p['net']) for p in D['pads']]
ptree = STRtree([i[0] for i in pad_items])
chan_nets = set(cells)
other = [(LineString([(t['x1'], t['y1']), (t['x2'], t['y2'])]).buffer(t['w'] / 2, cap_style=1), t['layer'], t['net']) for t in D['tracks'] if t['net'] not in chan_nets]
other += [(Point(v['x'], v['y']).buffer(v['d'] / 2), L, v['net']) for v in D['vias'] if v['net'] not in chan_nets for L in ('F.Cu', 'B.Cu')]
otree = STRtree([i[0] for i in other])
el, et, er, eb = D['edge']
inner = box(el + EDGE_M, et + EDGE_M, er - EDGE_M, eb - EDGE_M)

rows = []; res = {}
for g in groups:
    gset = set(g)
    ngo = [n for n in g if n in opens]
    clean = [n for n in g if n not in opens and (tb[n] or vb[n])]
    best = None
    for m in clean:
        o_m = cells[m][1]
        cp = {}; stat = {}; nonch = {}
        for n in g:
            dx, dy = cells[n][1][0] - o_m[0], cells[n][1][1] - o_m[1]
            gl = geoms_of(m, dx, dy); cp[n] = gl
            bad = collections.Counter(); nc = 0
            for gg, ly in gl:
                if not inner.contains(gg): bad['EDGE'] += 1
                for i in ptree.query(gg.buffer(CLR)):
                    ig, il, inet = pad_items[i]
                    if inet == n or ly not in il: continue
                    if ig.distance(gg) < CLR - 1e-6: bad['pad:' + (inet or '-')] += 1
                for i in otree.query(gg.buffer(CLR)):
                    ig, il, inet = other[i]
                    if il == ly and ig.distance(gg) < CLR - 1e-6: nc += 1
            stat[n] = bad; nonch[n] = nc
        # pairwise copies
        pair = collections.defaultdict(set)
        allg = [(n, gg, ly) for n in g for gg, ly in cp[n]]
        tr = STRtree([a[1] for a in allg])
        for k, (n, gg, ly) in enumerate(allg):
            for i in tr.query(gg.buffer(CLR)):
                n2, g2, l2 = allg[i]
                if n2 != n and l2 == ly and g2.distance(gg) < CLR - 1e-6:
                    pair[n].add(n2)
        statok = [n for n in g if not stat[n]]
        # greedy max clash-free subset among statok (open cells first)
        chosen = []
        for n in sorted(statok, key=lambda x: (x not in opens, len(pair[x]))):
            if all(n not in pair[c] for c in chosen): chosen.append(n)
        allclean = all(not stat[n] for n in g) and not any(pair[n] for n in g)
        score = (allclean, len([n for n in chosen if n in opens]), len(chosen))
        if best is None or score > best[0]:
            best = (score, m, chosen, stat, pair, nonch)
    if best is None:
        rows.append((g, ngo, None)); continue
    score, m, chosen, stat, pair, nonch = best
    nst = sum(1 for n in g if stat[n]); npair = sum(1 for n in g if pair[n])
    rows.append((g, ngo, dict(template=m, covered=len(chosen), allclean=score[0], open_covered=score[1], static_bad=nst,
                              pair_bad=npair, nonch_cells=sum(1 for n in g if nonch[n]),
                              why=collections.Counter(k for n in g for k in stat[n]).most_common(3))))

# designer measure
dpb = build(DS)
dtb = collections.defaultdict(list); dvb = collections.defaultdict(list)
for t in DS['tracks']: dtb[t['net']].append(t)
for v in DS['vias']: dvb[v['net']].append(v)


def shape(n, o):
    r = lambda a: round(a / TOL)
    segs = sorted((t['layer'], tuple(sorted([(r(t['x1'] - o[0]), r(t['y1'] - o[1])), (r(t['x2'] - o[0]), r(t['y2'] - o[1]))]))) for t in dtb[n])
    vs = sorted((r(v['x'] - o[0]), r(v['y'] - o[1])) for v in dvb[n])
    return json.dumps([segs, vs])


drows = []
for g, ngo, r in rows:
    shp = collections.Counter(); have = 0
    for n in g:
        if n in dpb and len(dpb[n]) == 2:
            s, o = sig(dpb[n]); have += 1
            shp[shape(n, o)] += 1
    top = shp.most_common(1)[0][1] if shp else 0
    drows.append((len(g), have, top))

L = ['# E532: lay the 120-channel array from one template per group (informational, offline)', '',
     'Groups = 2-pad nets with the same cap-to-electrode cell (offset 0.05, same footprint/rotation/side); only groups of 2+ cells. Clearance %.2f, edge %.2f. Template = a clean v68 cell translated onto every cell of its group (including the open and the other clean cells).' % (CLR, EDGE_M), '',
     '## T1 per group (gating: copies v copies, pads, edge)', '',
     '| cells | open | template | covered clash-free | all clean | open covered | cells hit pad/edge | cells hit another copy | non-channel clash cells (not gating) | main clashes |', '|---|---|---|---|---|---|---|---|---|---|']
for g, ngo, r in rows:
    if r is None: L.append('| %d | %d | none (no clean cell) | - | - | - | - | - | - | - |' % (len(g), len(ngo))); continue
    L.append('| %d | %d | %s | %d | %s | %d/%d | %d | %d | %d | %s |' % (len(g), len(ngo), r['template'], r['covered'], r['allclean'], r['open_covered'], len(ngo), r['static_bad'], r['pair_bad'], r['nonch_cells'], r['why']))
og = [(g, ngo, r) for g, ngo, r in rows if ngo]
fit = all(r and r['allclean'] for g, ngo, r in og)
L += ['', '## T2 designer: share of cells with the group\'s most common copper shape (0.05)', '', '| cells | designer cells found | same shape as the most common | share |', '|---|---|---|---|']
for a, b, c in drows:
    L.append('| %d | %d | %d | %s |' % (a, b, c, '%.2f' % (c / b) if b else '-'))
L += ['', 'Open-cell groups: %d; groups of open cells: %d, all clean: %s' % (len(groups), len(og), fit), '',
      'CALL: ' + ('ARRAY-FITS' if fit else 'ARRAY-CLASH')]
open('runs/builder/e532/array.md', 'w').write('\n'.join(L) + '\n')
print('\n'.join(L[-8:]))
print(len(groups), len(og), sum(len(g) for g, _, _ in rows))

# cross-group check: every group's best template copies on all its cells, all groups together (sanity + clash across groups)
allg = []
for g, ngo, r in rows:
    m = r['template']; o_m = cells[m][1]
    for n in g:
        for gg, ly in geoms_of(m, cells[n][1][0] - o_m[0], cells[n][1][1] - o_m[1]):
            allg.append((n, gg, ly))
tr = STRtree([a[1] for a in allg]); hit = set(); minq = 9
for n, gg, ly in allg:
    for i in tr.query(gg.buffer(0.5)):
        n2, g2, l2 = allg[i]
        if n2 != n and l2 == ly:
            d = g2.distance(gg); minq = min(minq, d)
            if d < CLR - 1e-6: hit.add((n, n2))
print('cross-group all-templates pairs clashing:', len(hit), 'min gap', round(minq, 3), 'copies', len(allg))
gid = {n: i for i, (g, _, _) in enumerate(rows) for n in g}
openg = {i for i, (g, ngo, _) in enumerate(rows) if ngo}
cg = collections.Counter(tuple(sorted((gid[a], gid[b]))) for a, b in hit if gid[a] != gid[b])
print('pairs cross-group', sum(cg.values()), 'involving open group', sum(v for k, v in cg.items() if openg.intersection(k)), 'open-open', sum(v for k, v in cg.items() if openg.issuperset(k)), 'same-group', sum(1 for a, b in hit if gid[a] == gid[b]))
print('cells clashing cross-group:', len({a for a, b in hit if gid[a] != gid[b]}), 'of', len(gid), 'open cells among them', len({a for a, b in hit if gid[a] != gid[b] and a in opens}))
print(sorted(cg.items(), key=lambda x: -x[1])[:6], 'open groups', sorted(openg))
