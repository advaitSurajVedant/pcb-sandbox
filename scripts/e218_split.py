"""E218 part A: first blocker of trunk-fail wires for given run jsons. usage: e218_split.py tag... (in runs/builder/e214)"""
import collections
import json
import sys

for t in sys.argv[1:]:
    r = json.load(open("runs/builder/e214/%s.json" % t))
    c = collections.Counter()
    for b in r["bundles"]:
        for x in b["fails"]:
            if x[1] != "trunk":
                continue
            if x[2] == "wire":
                c["self" if (len(x) > 5 and x[5] == b["idx"]) else "earlier_trunk"] += 1
            else:
                c[x[2]] += 1
    print(t, "laid", r.get("laid"), "/", r.get("wires"), dict(c))
