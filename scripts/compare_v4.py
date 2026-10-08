"""pcb-234: merge v4 batch results and compare with v3 (registry/runs/...-v3-01.json). Prints one JSON line."""
import json

FILES = ["mm-v4", "cf-v4", "b1-v4", "b2-v4"]
v3 = json.load(open("registry/runs/2026-10-07-builder-fr-keepout-v3-01.json"))["informational_metrics"]
v3 = list(v3.values())[0]
rows, t1, drop = {}, 0, []
for f in FILES:
    for line in open("runs/tmp/wip/%s.jsonl" % f):
        r = json.loads(line)
        t = r["tiers"]
        tw = t["detail"]["error_types"].get("track_width", 0)
        rows[r["board"]] = [v3[r["board"]][1], round(t["T2_legal_completion"], 3), v3[r["board"]][3], tw,
                            t["T3_drc_errors"], t["T1_shorts"]]
        t1 += t["T1_shorts"]
        if t["T2_legal_completion"] < v3[r["board"]][1] - 0.01:
            drop.append(r["board"])
out = {"n": len(rows), "T1_total": t1, "track_width_total": sum(v[3] for v in rows.values()),
       "mean_T2_v3": round(sum(v[0] for v in rows.values()) / len(rows), 3),
       "mean_T2_v4": round(sum(v[1] for v in rows.values()) / len(rows), 3),
       "drops_over_0.01": drop, "per_board [T2_v3, T2_v4, tw_v3, tw_v4, T3_v4, T1_v4]": rows}
json.dump(out, open("registry/runs/2026-10-07-builder-fr-keepout-v4-compare.json", "w"), indent=1)
print(json.dumps(out))
