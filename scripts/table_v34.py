import json
import os

rows = [json.loads(ln) for ln in open("runs/builder/fr-keepout-v29/fixed/v34.jsonl")]
exp = {"--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal"}
t = [{"board": r["board"], "route": r["route"], "open": r.get("open"), "counted_errors": r.get("errors"),
      "clean": r.get("clean"), "argv_ok": set(r["argv"]) == exp} for r in rows]
os.makedirs("runs/builder/fr-keepout-v34", exist_ok=True)
json.dump(t, open("runs/builder/fr-keepout-v34/table.json", "w"), indent=1)
print(len(t), sum(bool(x["clean"]) for x in t), all(x["argv_ok"] for x in t))
