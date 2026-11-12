import json, sys
d = json.JSONDecoder().raw_decode(open(sys.argv[1]).read())[0]
for k, v in d.items():
    print(k, type(v).__name__, (len(v) if hasattr(v, "__len__") else v), json.dumps(v)[:400])
