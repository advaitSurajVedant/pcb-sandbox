import json
d = json.load(open('runs/builder/e470/s2.json'))
for b in d['bundles']:
    print(b['bundle'], b['n'], b.get('direct'), b.get('layer'), b.get('ribbon_mm'), b.get('searches'))
for n in d['nets']:
    print(n['net'], n['a'], n['b'], n['joined'], n['clashes'], n['pad_hit_mm'], n['lane_mm'])
