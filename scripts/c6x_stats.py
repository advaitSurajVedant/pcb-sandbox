"""pcb-c6x: counts over runs/builder/c6x/screen.jsonl."""
import collections
import json

R = [json.loads(ln) for ln in open("runs/builder/c6x/screen.jsonl")]
print(len(R), len({r["board"] for r in R}))
err = [r for r in R if r["input_errors"] is None]
print("failed", len(err), collections.Counter(r["err"][:60] for r in err).most_common(3))
ok = [r for r in R if r["input_errors"] == 0]
print("clean", len(ok), dict(collections.Counter(r["tier"] for r in ok)))
print("all tiers", dict(collections.Counter(r["tier"] for r in R)))
n2 = [r for r in ok if r["nets"] >= 2]
print("clean nets>=2", len(n2), "authors", len({r["author_repo"] for r in n2}), dict(collections.Counter(r["tier"] for r in n2)))
low = [r for r in R if r["input_errors"] is not None and 0 < r["input_errors"] <= 5 and r["nets"] >= 2]
print("1-5 errors nets>=2", len(low))
t = collections.Counter()
for r in R:
    for k in r.get("input_types") or {}:
        t[k] += 1
print(dict(t))
