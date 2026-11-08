import json
t = json.load(open('data/trunks/c82febb9497cd46e.json'))
print(list(t.keys()))
for k, v in t.items():
    if isinstance(v, list):
        print(k, len(v), str(v[0])[:300])
    else:
        print(k, str(v)[:200])
c = json.load(open('runs/builder/e398/crossings.json'))
k = list(c)[1]
print(k, list(c[k].keys()), str(c[k]['hits'][:2]))
