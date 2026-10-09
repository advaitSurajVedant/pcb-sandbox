import collections
import json
P = [json.loads(x) for x in open("runs/builder/c6x/pool.jsonl")]
print(len(P), dict(collections.Counter("err" if "err" in p else ("dup" if p["dup"] > 0 else "ok") for p in P)))
ok = [p for p in P if "err" not in p and p["dup"] == 0]
print(dict(collections.Counter(p["tier"] for p in ok)))
