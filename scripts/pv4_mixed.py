import json
from collections import Counter
rows=[json.loads(l) for l in open("runs/builder/placement-v10/step1/rows.jsonl")]
print(list(rows[0].keys())[:25])
c=Counter()
for r in rows:
    t=r.get("tiers") or {}
    c[(r.get("P0_ok"), bool(t.get("clean_pass")))]+=1
print(c)
