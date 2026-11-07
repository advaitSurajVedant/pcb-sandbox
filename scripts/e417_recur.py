"""E417: do E416's blocker runs block an open in v63 c1/c2/c3? Writes runs/builder/e417/recur.json; prints a summary."""
import json, os, sys
DMAX = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0  # max open-to-run distance (mm)
src = open('scripts/e398_cross.py').read().rsplit('\nmain()', 1)[0]
g = {'__name__': 'e398x'}
exec(compile(src, 'e398', 'exec'), g)
cut = json.load(open('data/e417_cut.json'))
PL = g['PLANS']
out = {}
for b, key in PL.items():
    plan = json.load(open('data/trunks/%s.json' % key))
    runs = g['runs_of'](plan['segments'])
    idxs = [r['old_idx'] for r in cut[key]['runs']]
    out[b] = {}
    for c in ('c1', 'c2', 'c3'):
        p = 'runs/autopsy/fr-keepout@v63-e14-%s/dev-v2-rs2/%s.json' % (c, b)
        d = json.load(open(p))
        hit = {}
        for x in d['list']:
            if x.get('class') != 'wires':
                continue
            ab = (tuple(x['a']), tuple(x['b']))
            for n in x['blockers']:
                cand = [(min(g['segdist'](ab, s) for s in r['segs']), i) for i, r in enumerate(runs) if r['net'] == n]
                if not cand:
                    continue
                dd, i = min(cand)
                if i in idxs and dd < DMAX:
                    hit.setdefault(i, []).append(x['net'])
        out[b][c] = dict(opens=len(d['list']), blocker_runs_hit=len(hit), of=len(idxs), runs={str(k): v for k, v in hit.items()})
        print(b[9:25], c, 'opens', len(d['list']), 'cut-list runs blocking an open:', len(hit), 'of', len(idxs))
os.makedirs('runs/builder/e417', exist_ok=True)
json.dump(out, open('runs/builder/e417/recur.json', 'w'))
