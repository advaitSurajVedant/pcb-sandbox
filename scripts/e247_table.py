"""E247: clash table of literal runs. usage: e247_table.py DE|S"""
import collections
import json
import sys

d = json.load(open("runs/builder/e246/%s1/trace.json" % sys.argv[1]))
for mode in ("literal_alone", "literal"):
    if mode not in d:
        continue
    st = d[mode]
    cnt = collections.Counter()
    for x in st:
        for f in x["fails"]:
            cnt[(f[2].split("@")[0].split(" ")[0] if len(f) > 2 else str(f[1]))] += 1
    print(mode, "laid", sum(x["laid"] for x in st), "of", len(st), "vias", sum(x["vias"] for x in st), dict(cnt))
