import json, collections
r = json.load(open('runs/builder/e209/fast/rep.json'))
c = collections.Counter()
for i, b in enumerate(r['bundles']):
    for x in b.get('leg_why', []):
        c[(x[1], x[2])] += 1
        if c[(x[1], x[2])] <= 2:
            print(i, x)
print(dict(c))
