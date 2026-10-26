import json
import re
from collections import Counter

d = "runs/builder/e129/"
rows = [json.loads(l) for l in open(d + "dump.jsonl")]
json.dump(rows, open(d + "conflicts.json", "w"), indent=0)
print(len(rows), Counter(r["kind"] for r in rows))
tab = Counter()
for r in rows:
    t = r["type"]
    if t == "padvia":
        c = "ii/i pad via"
    elif t == "pad":
        c = "iv pad(same net)" if r.get("same_net") else "iv pad(other net)"
    elif t == "track":
        c = "iii track(same net)" if r.get("same_net") else "iii track(other net)"
    else:
        c = "iv " + t
    tab[(r["kind"], c)] += 1
for k, v in sorted(tab.items()):
    print(k, v)
for kind in ("ribbon", "tail"):
    ds = [(r["dist"], r["rule"]) for r in rows if r["kind"] == kind and r.get("dist") is not None]
    if ds:
        print(kind, "dist/rule min %.3f/%.3f  mean %.3f/%.3f" % (min(a for a, _ in ds), ds[0][1], sum(a for a, _ in ds) / len(ds), ds[0][1]))
