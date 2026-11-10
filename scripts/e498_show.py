import json, collections
d = json.load(open('runs/builder/e498/s1.json'))
for r in d['A']:
    print(r['net'], r['cls'], r['A_vias'], r['A_layers'], r['held_vias_near'][:2], r['held_B_runs_near'][:2], r['call'])
B = d['B']
print(collections.Counter((r['nvias'], tuple(sorted(r['layers_mm']))) for r in B))
print(collections.Counter(s[0] for r in B for s in r['spots']))
print(collections.Counter((s[1], s[2]) for r in B for s in r['spots']).most_common(6))
print([(r['net'], r['spots'][:2], r['layers_mm']) for r in B[:5]])
