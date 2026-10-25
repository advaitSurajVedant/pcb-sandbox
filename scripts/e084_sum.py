import json
from collections import defaultdict

rows = [json.loads(x) for x in open("runs/builder/e084/b/rows.jsonl")]
agg = defaultdict(lambda: defaultdict(list))
for r in rows:
    agg[r["site"]]["closed"].append(r["closed"])
    agg[r["site"]]["shorts"].append(r["shorts"] or 0)
    agg[r["site"]]["drc"].append(r["drc"] or 0)
per = defaultdict(lambda: defaultdict(list))
for r in rows:
    per[r["board"]][r["site"]].append(r["partial"])
tot = {s: sum(v["closed"]) for s, v in agg.items()}
out = {"n_rows": len(rows), "closed": tot, "ratio": round(tot["learned"] / max(1, tot["plain"]), 3),
       "shorts": {s: sum(v["shorts"]) for s, v in agg.items()}, "drc": {s: sum(v["drc"]) for s, v in agg.items()},
       "partial_mean": {b: {s: round(sum(x) / len(x), 4) for s, x in d.items()} for b, d in per.items()},
       "closed_by_board": {b: {s: sum(r["closed"] for r in rows if r["board"] == b and r["site"] == s) for s in ("plain", "learned")}
                           for b in per}}
out["boards_learned_better"] = sum(1 for d in out["partial_mean"].values() if d["learned"] > d["plain"])
out["bar_b"] = out["ratio"] >= 1.25 and not any(out["shorts"].values()) and not any(out["drc"].values()) and out["boards_learned_better"] >= 3
open("runs/builder/e084/b/summary.json", "w").write(json.dumps(out))
print(json.dumps(out, indent=0)[:1800])
