import json, collections, sys
r = json.load(open(sys.argv[1]))
print(collections.Counter(b["why"] for b in r["bundles"]))
fc = collections.Counter()
for b in r["bundles"]:
    for f in b.get("fails", []):
        fc[f["why"]] += 1
print(fc)
for b in r["bundles"][:int(sys.argv[2]) if len(sys.argv) > 2 else 6]:
    print(b["wires"], b["laid"], b["why"], b.get("lane_pitch"), b.get("fails", [])[:2])
