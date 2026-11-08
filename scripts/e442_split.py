"""E442: trunk-blocker count per open on v65's own E398 s2 run (karabas-nano, Aleste). Writes runs/builder/e442/s1.md, rows.json.
Blockers = autopsy 'blockers' (other nets crossing the open's path, top 6) of routed.kicad_pcb; trunk net = in data/trunks/<plan>.json.
Cut-adjacent: blocking trunk run (nearest run of that net to the open) ranked by plan-time crossings (runs/builder/e398/crossings.json)."""
import json, importlib.util, math, os, collections
spec = importlib.util.spec_from_file_location('a', 'tools/autopsy.py')
a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)
spec = importlib.util.spec_from_file_location('c', 'scripts/e398_cross.py')
src = open('scripts/e398_cross.py').read().replace('\nmain()', '\n').replace('import pcbnew', '')
ns = {}
exec(src, ns)
runs_of, segdist = ns['runs_of'], ns['segdist']
plans = {'Aleste-520EX_aleste': '1efb10c525127ea8', 'karabas-nano_karabas-nano-revB': 'c82febb9497cd46e'}
cut = json.load(open('data/e398_cut.json'))
cr = json.load(open('runs/builder/e398/crossings.json'))
os.makedirs('runs/builder/e442', exist_ok=True)
out = ['# E442 s1: trunk blockers per open on v65 own run (E398 s2; informational, one run each)',
       'Blockers = autopsy blockers (other nets in the open\'s way, top 6) on final routed.kicad_pcb; trunk = net in the trunk plan. No trunk-lay snapshot used (stages/ has none named so; final copper). Autopsy classes counted: all opens, and wires class separately.', '']
allrows = {}
for b, p in plans.items():
    wd = 'runs/builder/e398/s2/work/' + b
    d = a.autopsy(wd + '/routed.kicad_pcb', wd + '/input.kicad_pcb')
    plan = json.load(open('data/trunks/%s.json' % p))
    tr = {s['net'] for s in plan['segments']}
    runs = runs_of(plan['segments'])
    N = len(runs)
    ranked = cr['pcbench__' + b]['runs_ranked']
    rank = {r['idx']: k for k, r in enumerate(ranked)}
    crs = {r['idx']: r['cross'] for r in ranked}
    pct = cut[p]
    kcut = max(1, round(N * pct))
    thr = ranked[kcut - 1]['cross']
    cnt = collections.Counter()
    cnt1 = collections.Counter()
    rows = []
    for x in d['list']:
        tb = [n for n in x['blockers'] if n in tr]
        k = str(len(tb)) if len(tb) < 3 else '3+'
        cls = x.get('class')
        cnt[(cls, k)] += 1
        row = {'net': x['net'], 'class': cls, 'trunk_blockers': tb, 'n_blockers': len(x['blockers'])}
        if len(tb) == 1 and cls == 'wires':
            ab = (tuple(x['a']), tuple(x['b']))
            cand = [(min(segdist(ab, s) for s in r['segs']), i) for i, r in enumerate(runs) if r['net'] == tb[0]]
            dd, i = min(cand)
            row.update(run=i, cross=crs[i], rank=rank[i], cut=rank[i] < kcut, dist=round(dd, 2))
            # adjacent: not cut but within next 10% of runs (rank < kcut + 0.1N)
            row['near_cut'] = (not row['cut']) and rank[i] < kcut + 0.1 * N
            cnt1[('cut' if row['cut'] else ('near' if row['near_cut'] else 'far'))] += 1
        rows.append(row)
    allrows[b] = rows
    out += ['## %s' % b, 'opens %d, runs %d, cut pct %.2f -> top %d runs cut (cross >= %d); classes %s' % (
        len(d['list']), N, pct, kcut, thr, dict(collections.Counter(x.get('class') for x in d['list'])))]
    out += ['| class | 0 | 1 | 2 | 3+ |', '|-|-|-|-|-|']
    for cls in sorted({c for c, _ in cnt}, key=str):
        out.append('| %s | %s |' % (cls, ' | '.join(str(cnt[(cls, k)]) for k in ('0', '1', '2', '3+'))))
    out += ['1-trunk wires opens: ' + ', '.join('%s=%d' % kv for kv in sorted(cnt1.items())) +
            ' (cut = blocking run was in the cut set yet still blocks; near = rank within next 10%% of runs; far = lower)']
    out += ['1-trunk rows (cross, rank/%d): ' % N + '; '.join('%s x%d r%d%s' % (r['trunk_blockers'][0], r['cross'], r['rank'], ' CUT' if r['cut'] else '') for r in rows if 'rank' in r), '']
json.dump(allrows, open('runs/builder/e442/rows.json', 'w'))
open('runs/builder/e442/s1.md', 'w').write('\n'.join(out) + '\n')
print('\n'.join(l[:300] for l in out[3:]))
