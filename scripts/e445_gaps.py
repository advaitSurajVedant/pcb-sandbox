"""E445: which rule from pins alone picks the designer's pad gap for each trunk net? (informational; geometry only)
Run: /usr/bin/python3 scripts/e445_gaps.py   (needs pcbnew). Writes runs/builder/e445/rows.json and s1.md.
Gap = pair of pads of one footprint, mutual 2-nearest neighbours within 3.5 mm, neither on the net itself, usable on a layer
(SMD pad only on its side). A copper segment of the net 'goes through' the gap when it crosses the centre-to-centre line.
Decision = a gap D crossed by the designer's copper of trunk net N. Alternatives A(D) = gaps of the same footprint, within
8 mm of D and within 4 mm of one of N's pin-to-pin lines (Euclidean MST of N's pads; ratsnest), usable on the layer of that
designer segment. Rules pick one of A(D): R1 fewest straight MST lines of NON-trunk nets crossing the gap; R2 gap nearest
N's own MST lines; R3 widest clear width between its two pads (room for a via row). Ties count as no hit ('tie')."""
import json, math, collections, os, sys
import pcbnew

R = 'runs/builder/'
BOARDS = {
    'Aleste': ('1efb10c525127ea8', 'runs/fixtures/Aleste-520EX_aleste/raw.kicad_pcb'),
    'karabas-nano': ('c82febb9497cd46e', 'runs/fixtures/karabas-nano_karabas-nano-revB/raw.kicad_pcb'),
}
mm = pcbnew.ToMM


def seg_x(a, b, c, d):
    def o(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0


def seg_d(a, b, c, d):
    if seg_x(a, b, c, d):
        return 0.0

    def pd(p, q, r):
        dx, dy = r[0] - q[0], r[1] - q[1]
        L = dx * dx + dy * dy
        u = 0 if L == 0 else max(0, min(1, ((p[0] - q[0]) * dx + (p[1] - q[1]) * dy) / L))
        return math.hypot(p[0] - q[0] - u * dx, p[1] - q[1] - u * dy)
    return min(pd(a, c, d), pd(b, c, d), pd(c, a, b), pd(d, a, b))


def mst(pts):
    if len(pts) < 2:
        return []
    inn = {0}
    out = []
    while len(inn) < len(pts):
        best = None
        for i in inn:
            for j in range(len(pts)):
                if j in inn:
                    continue
                d = math.dist(pts[i], pts[j])
                if best is None or d < best[0]:
                    best = (d, i, j)
        inn.add(best[2])
        out.append((pts[best[1]], pts[best[2]]))
    return out


def load(name):
    key, ref = BOARDS[name]
    plan = json.load(open('data/trunks/%s.json' % key))
    b = pcbnew.LoadBoard(ref)
    pads = []
    for fp in b.GetFootprints():
        for p in fp.Pads():
            pos = p.GetPosition()
            sz = p.GetSize()
            pads.append(dict(fp=fp.GetReference(), x=mm(pos.x), y=mm(pos.y), net=p.GetNetname(), r=min(mm(sz.x), mm(sz.y)) / 2,
                             F=p.IsOnLayer(pcbnew.F_Cu), B=p.IsOnLayer(pcbnew.B_Cu)))
    des = []
    for t in b.GetTracks():
        if t.GetClass() == 'PCB_TRACK':
            s, e = t.GetStart(), t.GetEnd()
            des.append(((mm(s.x), mm(s.y)), (mm(e.x), mm(e.y)), 'F.Cu' if t.GetLayer() == pcbnew.F_Cu else 'B.Cu', t.GetNetname()))
    ours = [((s['a'][0], s['a'][1]), (s['b'][0], s['b'][1]), s['layer'], s['net']) for s in plan['segments']]
    return pads, des, ours


def gaps_of(pads):
    byfp = collections.defaultdict(list)
    for i, p in enumerate(pads):
        byfp[p['fp']].append(i)
    edges = set()
    for fp, ids in byfp.items():
        near = {}
        for i in ids:
            ds = sorted((math.hypot(pads[i]['x'] - pads[j]['x'], pads[i]['y'] - pads[j]['y']), j) for j in ids if j != i)
            near[i] = set(j for d, j in ds[:2] if d <= 3.5)
        for i in ids:
            for j in near[i]:
                if i in near[j]:
                    edges.add((min(i, j), max(i, j)))
    return sorted(edges)


def main():
    os.makedirs(R + 'e445', exist_ok=True)
    rows = []
    summ = {}
    netrule = {}
    for name in BOARDS:
        pads, des, ours = load(name)
        trunk = set(s[3] for s in ours)
        gaps = gaps_of(pads)
        G = []
        for i, j in gaps:
            a, b = pads[i], pads[j]
            G.append(dict(i=i, j=j, a=(a['x'], a['y']), b=(b['x'], b['y']), mid=((a['x'] + b['x']) / 2, (a['y'] + b['y']) / 2),
                          fp=a['fp'], nets=(a['net'], b['net']), width=math.dist((a['x'], a['y']), (b['x'], b['y'])) - a['r'] - b['r'],
                          F=a['F'] and b['F'], B=a['B'] and b['B']))
        bynet = collections.defaultdict(list)
        for p in pads:
            if p['net']:
                bynet[p['net']].append((p['x'], p['y']))
        lines = dict((n, mst(v)) for n, v in bynet.items())
        nontrunk_lines = [(n, a, b) for n, ls in lines.items() if n not in trunk for a, b in ls]
        dsegs = collections.defaultdict(list)
        osegs = collections.defaultdict(list)
        for s in des:
            if s[3] in trunk:
                dsegs[s[3]].append(s)
        for s in ours:
            osegs[s[3]].append(s)
        # overlap check: how much of our plan copper lies on top of designer copper (provenance sanity)
        on = tot = 0
        for n, ss in osegs.items():
            for s in ss:
                mid = ((s[0][0] + s[1][0]) / 2, (s[0][1] + s[1][1]) / 2)
                tot += 1
                if any(seg_d(mid, mid, d[0], d[1]) < 0.1 and d[2] == s[2] for d in dsegs[n]):
                    on += 1
        r1c = {}
        r1 = lambda g: r1c.setdefault(id(g), sum(1 for n, a, b in nontrunk_lines if seg_x(g['a'], g['b'], a, b)))
        stats = collections.Counter()
        for n in sorted(trunk):
            nl = lines.get(n, [])
            if not nl:
                continue

            def cross_set(segs):
                out = {}
                for gi, g in enumerate(G):
                    if n in g['nets']:
                        continue
                    for s in segs:
                        lay = s[2]
                        if not g['F' if lay == 'F.Cu' else 'B']:
                            continue
                        if seg_x(g['a'], g['b'], s[0], s[1]):
                            out[gi] = lay
                            break
                return out
            D = cross_set(dsegs[n])
            O = cross_set(osegs[n])
            for gi, lay in D.items():
                g = G[gi]
                A = [hi for hi, h in enumerate(G) if h['fp'] == g['fp'] and n not in h['nets'] and math.dist(h['mid'], g['mid']) <= 8
                     and h['F' if lay == 'F.Cu' else 'B'] and min(seg_d(h['a'], h['b'], a, b) for a, b in nl) <= 4]
                if gi not in A:
                    A.append(gi)
                picks = {}
                expd = {}
                for rule, key in (('R1', lambda h: (r1(G[h]), 0)), ('R2', lambda h: (min(seg_d(G[h]['a'], G[h]['b'], a, b) for a, b in nl), 0)),
                                  ('R3', lambda h: (-G[h]['width'], 0))):
                    vals = sorted((key(h)[0], h) for h in A)
                    best = [h for v, h in vals if abs(v - vals[0][0]) < 1e-6]
                    expd[rule] = (gi in best) / len(best)
                    if len(vals) > 1 and abs(vals[0][0] - vals[1][0]) < 1e-6:
                        picks[rule] = 'tie'
                    else:
                        picks[rule] = vals[0][1]
                ours_hit = gi in O and any(True for _ in [0])
                near_o = [oi for oi in O if oi in A]
                row = dict(board=name, net=n, layer=lay, nalt=len(A), designer=gi, ours=near_o, ours_hit=gi in O,
                           **dict((r, ('tie' if p == 'tie' else p == gi)) for r, p in picks.items()))
                rows.append(row)
                stats['dec'] += 1
                stats['multi'] += len(A) > 1
                if len(A) > 1:
                    stats['ours'] += gi in O
                    stats['ours_any'] += bool(near_o)
                    stats['random_exp'] += 1.0 / len(A)
                    stats['alt_sum'] += len(A)
                    for r in ('R1', 'R2', 'R3'):
                        stats[r + '_exp'] += expd[r]
                        stats[r] += row[r] is True
                        stats[r + '_tie'] += row[r] == 'tie'
        summ[name] = dict(trunks=len(trunk), gaps=len(G), plan_on_designer=round(on / max(1, tot), 2), **stats)
        # per-net: all multi-alternative decisions matched by the rule
        for r in ('R1', 'R2', 'R3'):
            by = collections.defaultdict(list)
            for w in rows:
                if w['board'] == name and w['nalt'] > 1:
                    by[w['net']].append(w[r] is True)
            netrule[(name, r)] = dict((n, all(v)) for n, v in by.items())
    # the 77: E441 rows on Aleste with trunk blockers and 'taken, trunk moved in'
    e441 = [x for x in json.load(open(R + 'e441/rows.json')) if x.get('gap') == 'taken, trunk moved in']
    mv = {}
    for r in ('R1', 'R2', 'R3'):
        nr = netrule[('Aleste', r)]
        allm = anym = unk = 0
        for x in e441:
            tb = x['trunk_blockers']
            ok = [nr.get(b) for b in tb]
            allm += all(o is True for o in ok)
            anym += any(o is True for o in ok)
            unk += any(o is None for o in ok)
        mv[r] = dict(all_blockers_fixed=allm, any_blocker_fixed=anym, some_blocker_untested=unk, of=len(e441))
    json.dump(dict(summary=summ, moves=mv, rows=rows), open(R + 'e445/rows.json', 'w'), indent=0)
    out = ['# E445 s1: which rule picks the designer pad gap (informational; geometry only, one lay each)', '']
    for name, s in summ.items():
        out.append('%s: %s' % (name, json.dumps(s)))
    out.append('moves of the E441 "taken, trunk moved in" opens (%d): %s' % (len(e441), json.dumps(mv)))
    open(R + 'e445/s1.md', 'w').write('\n'.join(out) + '\n')
    print('\n'.join(out))


main()
