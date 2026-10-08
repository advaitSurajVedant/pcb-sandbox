"""Copy fr-keepout dev results.jsonl to runs/builder/dev-gh-v13/<id>.jsonl and print one summary row."""
import json
import shutil

src = "runs/eval/fr-keepout/dev/results.jsonl"
r = json.loads(open(src).readline())
shutil.copy(src, "runs/builder/dev-gh-v13/" + r["board"] + ".jsonl")
t = r["tiers"]
row = dict(board=r["board"], status=r["status"], T0=t["T0_integrity_ok"], T1=t["T1_shorts"],
           T2=round(t["T2_legal_completion"], 3), unconnected=t["detail"].get("unconnected_legal"),
           T3=t["T3_drc_errors"], runtime_s=r["runtime_s"])
print(json.dumps(row))
open("runs/builder/dev-gh-v13/rows.txt", "a").write(json.dumps(row) + "\n")
