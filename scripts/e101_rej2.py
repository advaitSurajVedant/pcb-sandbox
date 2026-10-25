import json, collections
r = json.load(open("runs/builder/e101/rejects.json"))
c = collections.Counter()
n = 0
for e in r:
    ks = sorted(e["new_by_obj"])
    zone = [k for k in ks if "Zone" in k]
    other = [k for k in ks if "Zone" not in k]
    c[(e["board"], "zone_only" if not other else "zone+other" if zone else "nozone")] += 1
    if other and n < 12:
        n += 1
        print(e["board"], e["net"], e["shift"], e["moved"], {k: e["new_by_obj"][k] for k in other})
print(dict(c))
