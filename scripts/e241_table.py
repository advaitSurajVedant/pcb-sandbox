import json, collections, sys
for arm, d in (("S", "e240S"), ("DE", "e241DE")):
    t = json.load(open(f"runs/builder/{d}/trace.json"))["sequence"]
    bus = collections.OrderedDict()
    for x in t:
        k = str(x["bundle"])
        b = bus.setdefault(k, [0, 0, collections.Counter()])
        b[0] += 1; b[1] += x["laid"]
        for f in (x["fails"] or []):
            b[2][str(f.get("kind", f) if isinstance(f, dict) else f)[:12]] += 1
    print(arm, sum(v[1] for v in bus.values()), "of", sum(v[0] for v in bus.values()))
    print("  ", {k: (v[1], v[0], dict(v[2])) for k, v in bus.items()})
