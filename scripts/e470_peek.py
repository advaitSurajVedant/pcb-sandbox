import json
d = json.load(open('runs/builder/e465/table.json'))
for r in d['report']:
    print([r.get(k) for k in ('a', 'b', 'n', 'order', 'laid', 'layer', 'ribbon_mm', 'hits')])
d = json.load(open('runs/builder/e470/s1.json'))
for p in d['nets']:
    print(p['net'], p['a'], p['b'], p['clashes'], p['pad_hit_mm'], p['lane_mm'])
