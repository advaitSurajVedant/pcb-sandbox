import json
d = json.load(open('runs/builder/e148/s7.json'))
for k, v in d.items():
    if isinstance(v, dict):
        out = {}
        for a, b in v.items():
            if a == 'drc' and isinstance(b, dict):
                out[a] = (b.get('errors'), b.get('unconnected'))
            else:
                out[a] = b
        print(k[-24:], json.dumps(out)[:380])
    else:
        print(k, str(v)[:200])
