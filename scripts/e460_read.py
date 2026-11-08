"""E460: top-10 Aleste gap bundles x (designer mm, ours mm, plan mm, group, lay verdict + reasons). Writes runs/builder/e460/table.json"""
import json, math, collections
A = json.load(open('runs/autopsy/fr-keepout@v64-e14-c3/dev-v2-rs2/pcbench__Aleste-520EX_aleste.json'))
rep = A['via_plan']['bundle_report']['list']
lay = json.load(open('runs/builder/e460/lay.json'))
groups = lay['groups']
plan = {}
for f in __import__('pathlib').Path('data/trunks-v62').glob('*.json'):
    d = json.load(open(f))
    if d.get('board') == 'aleste':
        for s in d['segments']:
            plan[s['net']] = plan.get(s['net'], 0) + math.hypot(s['a'][0] - s['b'][0], s['a'][1] - s['b'][1])
for r in rep:
    r['gap'] = r['designer_mm'] - r['ours_mm']
rep.sort(key=lambda r: -r['gap'])
rows = []
for r in rep[:10]:
    ns = set(r['nets'])
    best = None
    for gi, g in enumerate(groups):
        ov = len(ns & set(g.get('uw_nets', [])))
        if ov and (best is None or ov > best[0]):
            best = (ov, gi)
    row = dict(a=r['a'], b=r['b'], wires=r['wires'], designer=r['designer_mm'], ours=r['ours_mm'], gap=round(r['gap']),
               plan=round(sum(plan.get(n, 0) for n in ns)))
    if best:
        g = groups[best[1]]
        row.update(group=best[1], ov=best[0], gwires=g['wires'], parts=g.get('parts'), laid=g['laid'], why=g.get('why'), r460=g.get('r460'),
                   ends=[round(x) for x in g['ends']], w_planned=g.get('w_planned'))
    rows.append(row)
json.dump(rows, open('runs/builder/e460/table.json', 'w'), indent=1)
print(collections.Counter(str(g.get('why')) for g in groups))
for x in rows:
    print(x['a'], x['b'], x['wires'], x['designer'], x['ours'], x['gap'], x['plan'], x.get('group'), x.get('laid'), x.get('why'), json.dumps((x.get('r460') or {}).get('search')))
