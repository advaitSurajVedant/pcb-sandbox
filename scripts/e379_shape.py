import json
import sys

d = json.load(open(sys.argv[1]))
print(list(d))
for k, v in d.items():
    if isinstance(v, list) and v:
        print(k, len(v), json.dumps(v[0])[:700])
    elif not isinstance(v, (list, dict)):
        print(k, v)
    elif isinstance(v, dict):
        print(k, json.dumps(v)[:300])
