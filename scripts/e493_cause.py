import json, collections
for a in 'OP':
    d = json.load(open(f'runs/builder/e492/{a}/autopsy.json'))
    c = collections.Counter(r.get('cause') for r in d.get('opens', d.get('open', [])) if isinstance(r, dict))
    print(a, dict(c) or list(d)[:12])
