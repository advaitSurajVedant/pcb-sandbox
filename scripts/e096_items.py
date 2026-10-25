import json, collections, sys
d = json.load(open(sys.argv[1]))
c = collections.Counter()
ex = {}
for v in d["violations"]:
    k = (v["type"],) + tuple(sorted(i["description"].split(" [")[0].split(" on ")[0][:10] for i in v["items"]))
    c[k] += 1
    ex.setdefault(k, v["description"] + " | " + " / ".join(i["description"][:60] for i in v["items"]))
for k, n in c.items():
    print(n, k, ex[k][:230])
