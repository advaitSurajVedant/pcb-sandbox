import json
from collections import defaultdict
rows = defaultdict(dict)
for r in (1, 2, 3):
    for ln in open(f"runs/eval/fr-keepout@v40-e11-r{r}/dev-v2-rs2/results.jsonl"):
        j = json.loads(ln)
        rows[j.get("board") or j.get("name")][r] = j
print(len(rows), list(next(iter(rows.values())).values())[0].keys())
print(json.dumps(list(rows.values())[0][1]["tiers"])[:300])
best = []
for b, d in rows.items():
    if len(d) == 3 and all(x["tiers"].get("clean_pass") or x["tiers"].get("clean") for x in d.values()):
        best.append((max(x["runtime_s"] for x in d.values()), b))
best.sort(reverse=True)
print(best[:4])
