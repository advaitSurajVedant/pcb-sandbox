import json
from collections import defaultdict
rs = [json.loads(x) for x in open("runs/builder/e311/full/rows.jsonl")]
g = defaultdict(list)
for r in rs:
    if r.get("status") == "ok":
        g[r["board"]].append(r)
for b, v in g.items():
    pick = [r["unconnected_legal"] for r in v if r.get("v9_pick")]
    print(b[:22], "n=%d" % len(v), "v9pick", pick, "best", min(r["unconnected_legal"] for r in v),
          "all", sorted(r["unconnected_legal"] for r in v))
print("ok rows", sum(len(v) for v in g.values()), "of", len(rs))
