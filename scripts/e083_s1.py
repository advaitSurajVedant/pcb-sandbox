import json

rows = [json.loads(line) for line in open("runs/builder/e083/rows.jsonl")]
rows = [r for r in rows if r["arm"] in ("grouped", "alone")]
json.dump({"rows": rows, "note": "stored Router v40 r3; clearance = max(autopsy, netclass, pad_to_mask); informational"},
          open("runs/builder/e083/s1.json", "w"), indent=1)
print(json.dumps([(r["board"][-12:], r["arm"], r["via_opens_closed"], r["via_opens_before"], r["opens_after"],
                   r["shorts"], r["drc_errors"], r["vias_added"], r["seconds"]) for r in rows]))
