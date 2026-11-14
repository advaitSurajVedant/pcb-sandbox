import json, sys
d = json.load(open(sys.argv[1]))
print(list(d)[:30])
for k, v in d.items():
    if isinstance(v, list) and v:
        print(k, len(v), json.dumps(v[0])[:500])
    elif isinstance(v, dict):
        print(k, 'dict', list(v)[:10])
