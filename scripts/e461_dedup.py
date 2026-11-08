import json
rows = json.load(open('runs/builder/e461/rows.json'))
A = json.load(open('runs/autopsy/fr-keepout@v64-e14-c3/dev-v2-rs2/pcbench__Aleste-520EX_aleste.json'))['via_plan']['bundle_report']
rep = A['list']
# row order in rows.json is sorted; rebuild with nets from rep keyed by (a,b)
nets = {(r['a'], r['b']): tuple(sorted(r['nets'])) for r in rep}
seen = {}
for r in rows:
    k = nets[(r['a'], r['b'])]
    if k in seen:
        seen[k]['dup'] += 1
        continue
    r['dup'] = 1
    seen[k] = r
u = list(seen.values())
tot = {}
for r in u:
    g = max(r['des'] - r['fin'], 0)
    r['g'] = g
    t = tot.setdefault(r['tag'], [0, 0.0])
    t[0] += 1; t[1] += g
S = sum(v[1] for v in tot.values())
print(len(u), 'unique net sets of', len(rows), 'pairs; summed gap(>=0)', round(S), '(autopsy designer-kept 5806)')
for t, v in tot.items():
    print(t, v[0], 'sets', round(v[1]), 'mm', round(100 * v[1] / S), '%')
u.sort(key=lambda r: -r['g'])
json.dump(u, open('runs/builder/e461/unique.json', 'w'), indent=1)
for r in [x for x in u if x['tag'] == 'both'][:10]:
    print(r['a'], r['b'], r['n'], 'des', r['des'], 'plan', r.get('plan'), 'fin', r['fin'], 'gap', round(r['g']), 'dup', r['dup'])
