import json, sys, collections
for p in sys.argv[1:]:
    d = json.load(open(p))
    v = d.get("violations", [])
    print(p, len(v), dict(collections.Counter(x["type"] for x in v)), "unconnected", len(d.get("unconnected_items", [])))
