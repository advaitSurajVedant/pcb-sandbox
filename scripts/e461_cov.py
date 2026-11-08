import json, pathlib, importlib.util
sp = importlib.util.spec_from_file_location('autopsy', 'tools/autopsy.py'); a = importlib.util.module_from_spec(sp); sp.loader.exec_module(a)
R = pathlib.Path('runs/eval/fr-keepout@v64-e14-c3/dev-v2-rs2/pcbench__Aleste-520EX_aleste/s0')
A = json.load(open('runs/autopsy/fr-keepout@v64-e14-c3/dev-v2-rs2/pcbench__Aleste-520EX_aleste.json'))['via_plan']['bundle_report']
rep = A['list']
plan = {}
for f in pathlib.Path('data/trunks-v62').glob('*.json'):
    d = json.load(open(f))
    if d.get('board', '').endswith('Aleste-520EX_aleste'):
        for s in d['segments']:
            plan.setdefault(s['net'], []).append((s['a'][0], s['a'][1], s['b'][0], s['b'][1], s['w'], s['layer']))
bn = {n for r in rep for n in r['nets']}
print('plan nets', len(plan), '; matched', len(bn & set(plan)), 'of', len(bn), 'bundle nets; keys', [k for k in A if k != 'list'][:8])
des = a._segs_by_net(a.parse_board(a._designer(pathlib.Path('.'), 'pcbench__Aleste-520EX_aleste')))
def sbs(by, nets, pp): return sum(a._side_by_side(by.get(nets[i]), by.get(nets[i+1]), pitch=pp) for i in range(len(nets)-1))
rows = []; tot = {}
for r in rep:
    ns = r['nets']; pp = min(r['pitch_a'], r['pitch_b']); k = sum(n in plan for n in ns)
    tag = 'both' if k == len(ns) else 'none' if k == 0 else 'one'
    gap = r['designer_mm'] - r['ours_mm']
    row = dict(a=r['a'], b=r['b'], n=len(ns), tag=tag, des=r['designer_mm'], fin=r['ours_mm'], gap=gap)
    if tag == 'both': row['plan'] = round(sbs(plan, ns, pp))
    rows.append(row)
    t = tot.setdefault(tag, [0, 0, 0]); t[0] += 1; t[1] += gap; t[2] += max(gap, 0)
print(len(rep), 'pairs; total gap', round(sum(x['gap'] for x in rows)), 'A:', {k: v for k, v in A.items() if k != 'list' and not isinstance(v, (list, dict))})
for t, v in tot.items(): print(t, 'pairs', v[0], 'gap', round(v[1]), 'poswise', round(v[2]))
rows.sort(key=lambda x: -x['gap'])
json.dump(rows, open('runs/builder/e461/rows.json', 'w'), indent=1)
for x in [y for y in rows if y['tag'] == 'both'][:12]: print(json.dumps(x))
