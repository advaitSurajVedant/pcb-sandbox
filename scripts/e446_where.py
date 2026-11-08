"""E446: (a) at E445 decisions (2+ gaps) where our trunk plan passes none of the alternatives, where does our net go?
(b) per designer ribbon, how many distinct designer gaps its trunks use at each part. Informational; geometry only.
Run: /usr/bin/python3 scripts/e446_where.py   (reuses scripts/e445_gaps.py helpers; writes runs/builder/e446/)"""
import json, math, os, collections, importlib.util
src = open('scripts/e445_gaps.py').read().rsplit('\nmain()', 1)[0]
exec(compile(src, 'e445', 'exec'), globals())

spec = importlib.util.spec_from_file_location('autopsy', 'tools/autopsy.py')
AP = importlib.util.module_from_spec(spec)
spec.loader.exec_module(AP)
INP = {'Aleste': 'data/boards/pcbench__Aleste-520EX_aleste/input.kicad_pcb',
       'karabas-nano': 'data/boards/pcbench__karabas-nano_karabas-nano-revB/input.kicad_pcb'}
O = 'runs/builder/e446/'
NEAR = 8.0


def lay_ok(g, lay):
    return g['F' if lay == 'F.Cu' else 'B']


def main2():
    os.makedirs(O, exist_ok=True)
    rows, summ = [], {}
    for name in BOARDS:
        pads, des, ours = load(name)
        trunk = set(s[3] for s in ours)
        G = []
        for i, j in gaps_of(pads):
            a, b = pads[i], pads[j]
            G.append(dict(a=(a['x'], a['y']), b=(b['x'], b['y']), mid=((a['x'] + b['x']) / 2, (a['y'] + b['y']) / 2), fp=a['fp'],
                          nets=(a['net'], b['net']), F=a['F'] and b['F'], B=a['B'] and b['B']))
        dsegs, osegs = collections.defaultdict(list), collections.defaultdict(list)
        for s in des:
            if s[3] in trunk:
                dsegs[s[3]].append(s)
        for s in ours:
            osegs[s[3]].append(s)
        bynet = collections.defaultdict(list)
        for p in pads:
            if p['net']:
                bynet[p['net']].append((p['x'], p['y']))
        lines = dict((n, mst(v)) for n, v in bynet.items())

        def cross(n, segs):
            out = {}
            for gi, g in enumerate(G):
                if n in g['nets']:
                    continue
                for s in segs:
                    if lay_ok(g, s[2]) and seg_x(g['a'], g['b'], s[0], s[1]):
                        out[gi] = s[2]
                        break
            return out
        D = {n: cross(n, dsegs[n]) for n in trunk}
        Oc = {n: cross(n, osegs[n]) for n in trunk}
        cat = collections.Counter()
        parts = collections.Counter()
        for n in sorted(trunk):
            nl = lines.get(n, [])
            if not nl:
                continue
            for gi, lay in D[n].items():
                g = G[gi]
                A = [hi for hi, h in enumerate(G) if h['fp'] == g['fp'] and n not in h['nets'] and math.dist(h['mid'], g['mid']) <= NEAR
                     and lay_ok(h, lay) and min(seg_d(h['a'], h['b'], a, b) for a, b in nl) <= 4]
                if gi not in A:
                    A.append(gi)
                if len(A) < 2 or any(oi in A for oi in Oc[n]):
                    continue
                near_gaps = [oi for oi in Oc[n] if math.dist(G[oi]['mid'], g['mid']) <= NEAR]
                dmin = min([seg_d(g['mid'], g['mid'], s[0], s[1]) for s in osegs[n]] or [999])
                if not osegs[n]:
                    c, who = 'not_in_plan', ''
                elif near_gaps:
                    others = [G[oi]['fp'] for oi in near_gaps if G[oi]['fp'] != g['fp']]
                    if others:
                        c, who = 'other_part', collections.Counter(others).most_common(1)[0][0]
                    else:
                        c, who = 'same_part_outside_alts', g['fp']
                elif dmin <= NEAR:
                    c, who = 'open_field', ''
                else:
                    c, who = 'other_far', ''
                cat[c] += 1
                if who:
                    parts[(c, who)] += 1
                rows.append(dict(board=name, part='a', net=n, fp=g['fp'], cat=c, who=who, dmin=round(dmin, 1)))
        br = AP.bundles_only(INP[name])['list']
        bk = collections.Counter()
        brow = []
        for bi_, b in enumerate(br):
            nets = [x for x in b['nets'] if x in trunk]
            byfp = collections.defaultdict(lambda: collections.defaultdict(set))
            for n in nets:
                for gi in D[n]:
                    byfp[G[gi]['fp']][gi].add(n)
            for fp, gd in byfp.items():
                ntr = len(set(n for s in gd.values() for n in s))
                if ntr < 2:
                    continue
                k = len(gd)
                bucket = '1' if k == 1 else '2' if k == 2 else '3+'
                bk[bucket] += 1
                brow.append(dict(board=name, part='b', ribbon=bi_, ends=[b['a'], b['b']], fp=fp, trunks=ntr, gaps=k, bucket=bucket,
                                 own_end=fp in (b['a'], b['b'])))
        nonend = collections.Counter(r['bucket'] for r in brow if not r['own_end'])
        summ[name] = dict(trunk_nets=len(trunk), a_total=sum(cat.values()), a_cat=dict(cat),
                          a_top_parts=[(c, w, k) for (c, w), k in parts.most_common(6)],
                          ribbons=len(br), ribbons_with_trunks=len(set(r['ribbon'] for r in brow)), b_part_counts=dict(bk),
                          b_part_counts_not_endpoint_parts=dict(nonend))
        rows += brow
    json.dump(dict(summary=summ, rows=rows), open(O + 'rows.json', 'w'), indent=0)
    out = ['# E446 s1: where our trunks run at the designer gap decisions; gaps per designer ribbon (informational; geometry only)', '']
    for name, s in summ.items():
        a = s['a_total'] or 1
        out.append('## %s' % name)
        out.append('(a) decisions (2+ gaps) our plan passes none of: %d. Categories: %s' % (s['a_total'], json.dumps(s['a_cat'])))
        out.append('   shares: ' + ', '.join('%s %.0f%%' % (k, 100 * v / a) for k, v in sorted(s['a_cat'].items(), key=lambda x: -x[1])))
        out.append('   top parts: %s' % json.dumps(s['a_top_parts']))
        out.append("(b) ribbons %d (%d with 2+ trunks passing a part). (ribbon, part) pairs by distinct gaps used: %s; excluding the ribbon's own end parts: %s"
                   % (s['ribbons'], s['ribbons_with_trunks'], json.dumps(s['b_part_counts']), json.dumps(s['b_part_counts_not_endpoint_parts'])))
        out.append('')
    open(O + 's1.md', 'w').write('\n'.join(out))
    print('\n'.join(out))


main2()
