import json, collections
rows = [json.loads(l) for l in open("runs/builder/e084/b/rows.jsonl")]
last = {}
for r in rows: last[(r["board"], r["run"], r["site"])] = r
agg = collections.defaultdict(lambda: collections.defaultdict(float))
for (b, run, s), r in last.items():
    a = agg[s]; a["closed"] += r["closed"]; a["shorts"] += r["shorts"] or 0; a["drc"] += r["drc"] or 0; a["after"] += r["opens_after"]; a["n"] += 1
    agg[(b, s)]["closed"] += r["closed"]; agg[(b, s)]["partial"] += r["partial"] / 3
for k, v in agg.items(): print(k, dict(v))
