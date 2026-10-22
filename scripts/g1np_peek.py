import json, collections
rows = [json.loads(l) for l in open("runs/referee/pcb-932l/numbers.jsonl")]
print(collections.Counter(r["side"] for r in rows))
s = json.load(open("eval/structure_records/dev-v2-rs2.json"))
b = next(iter(s["boards"].values()))
print(list(b)[:5], list(b["record"])[:12])
