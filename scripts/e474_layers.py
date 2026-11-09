import json, collections
out = {}
for m in ("designer", "rowb"):
    f = json.load(open("runs/builder/e474/s1/%s/fans.json" % m))["fans"]
    c = collections.defaultdict(collections.Counter)
    for x in f: c[x["ref"]][str(x["lane_layer"])] += 1
    out[m] = {k: dict(v) for k, v in sorted(c.items())}
    print(m, out[m])
