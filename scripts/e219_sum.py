import collections, json, sys
r = json.load(open(sys.argv[1]))
c = collections.Counter()
for b in r["bundles"]:
    for x in b["fails"]:
        if x[1] != "trunk":
            continue
        if x[2] == "wire":
            c["self" if (len(x) > 5 and x[5] == b["idx"]) else "earlier_trunk"] += 1
        else:
            c[x[2]] += 1
print("laid", r.get("laid"), "/", r.get("wires"), dict(c))
