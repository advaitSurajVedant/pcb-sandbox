import json
rows = [json.loads(l) for l in open("runs/eval/fr-keepout@v37-e10-r1/dev-v2-rs2/results.jsonl")]
r = rows[0]
print([k for k in r if k != "candidate_info"])
print([k for k in r["tiers"] if k != "detail"])
print(list(r["tiers"]["detail"].keys())[:30])
sel = []
clean = []
for r in rows:
    t = r["tiers"]
    u = t["detail"]["unconnected_legal"]
    if t.get("clean_pass"):
        clean.append(r["board"])
    elif u <= 9:
        sel.append((r["board"], u, t["T3_drc_errors"]))
print(len(sel), sel)
print(len(clean))
json.dump({"unclean": sel, "clean": clean}, open("runs/builder/s3wl_sel.json", "w"))
