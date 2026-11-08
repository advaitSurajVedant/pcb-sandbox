import json
u = json.load(open('runs/builder/e461/unique.json'))
rows = json.load(open('runs/builder/e461/rows.json'))
print('unique des', round(sum(r['des'] for r in u)), 'fin', round(sum(r['fin'] for r in u)))
print('all-pairs des', round(sum(r['des'] for r in rows)), 'fin', round(sum(r['fin'] for r in rows)), 'gap', round(sum(r['des'] - r['fin'] for r in rows)))
print('pairs with des>fin only', round(sum(max(r['des'] - r['fin'], 0) for r in rows)))
for r in u:
    if r['tag'] == 'none':
        print(r['a'], r['b'], r['n'], r['des'], r['fin'], 'dup', r['dup'])
