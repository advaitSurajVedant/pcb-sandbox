"""pcb-3yu step 1b item 1: per board with fallback.added>0, fallback timing from a Referee run's results.jsonl (no DRC)."""
import json
import sys

src, out = sys.argv[1], sys.argv[2]
rows = []
for ln in open(src):
    r = json.loads(ln)
    fb = (r.get("candidate_info") or {}).get("fallback") or {}
    if not fb.get("added"):
        continue
    bs = [b.get("s", 0) for b in fb.get("batches", [])]
    rows.append({"board": r["board"], "stopped": fb.get("stopped"), "drc0_s": fb.get("drc0_s"),
                 "batch_sum_s": round(sum(bs), 1), "batch_max_s": max(bs, default=0),
                 "before": fb.get("before"), "after": fb.get("after"), "added": fb["added"],
                 "T5_runtime_s": r.get("runtime_s"), "status": r.get("status")})
with open(out, "w") as f:
    for r in rows:
        f.write(json.dumps(r) + "\n")
print(json.dumps({"boards": len(rows), "stopped_time": sum(r["stopped"] == "time" for r in rows),
                  "past_260s": sum((r["T5_runtime_s"] or 0) > 260 for r in rows),
                  "max_drc0_s": max(r["drc0_s"] or 0 for r in rows),
                  "max_runtime_s": max(r["T5_runtime_s"] or 0 for r in rows)}))
