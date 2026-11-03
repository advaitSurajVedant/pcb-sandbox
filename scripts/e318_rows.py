import json
d = json.load(open('runs/builder/e318/lanes.json'))
print(len(set(d['nets'])), len(d['nets']))
v = json.load(open('runs/builder/e315/viarows.json'))
rows = [(r['a'], r['b'], r['wires']) for r in v['rows']]
print(rows)
want = {(a, b) for a, b, _ in rows}
for i, x in enumerate(d['groups']):
    ps = set(x.get('parts', []))
    if any(a in ps and b in ps for a, b in want):
        print(i, x.get('parts'), x['wires'], x.get('laid'), x.get('why'), x.get('run_mm'))
print(d['rows'])
