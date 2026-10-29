"""E217: per failed bundle, the first blocker of its failed trunk wires. usage: e217_blockers.py k|p -> runs/builder/e217/blockers_<w>.jsonl + summary line."""
import collections
import json
import sys

w = sys.argv[1]
r = json.load(open("runs/builder/e214/e217%s0.json" % w))
rows = []
for b in r["bundles"]:
    fl = [f for f in b["fails"] if f[1] == "trunk"]
    other = collections.Counter(f[1] for f in b["fails"] if f[1] != "trunk")
    if not fl and not other:
        continue
    kinds = collections.Counter()
    owners = collections.Counter()
    for f in fl:
        if f[2] == "wire":
            o = f[5] if len(f) > 5 else None
            kinds["self" if o == b["idx"] else "earlier_trunk"] += 1
            owners[o] += 1
        else:
            kinds[f[2] if f[2] in ("pad", "hole", "edge", "via") else f[2]] += 1
    rows.append(dict(board=w, idx=b["idx"], laid=b["laid"], wires=b["wires"], trunk_fail_kinds=dict(kinds),
                     blocker_bundles={str(k): v for k, v in owners.items()}, other_fails=dict(other)))
with open("runs/builder/e217/blockers_%s.jsonl" % w, "w") as fh:
    for x in rows:
        fh.write(json.dumps(x) + "\n")
tot = collections.Counter()
for x in rows:
    tot.update(x["trunk_fail_kinds"])
print(w, "trunk-fail wires by first blocker:", dict(tot), "bundles with trunk fails:", sum(1 for x in rows if x["trunk_fail_kinds"]))
for x in rows:
    if x["trunk_fail_kinds"]:
        print(x["idx"], "%d/%d" % (x["laid"], x["wires"]), x["trunk_fail_kinds"], x["blocker_bundles"])
