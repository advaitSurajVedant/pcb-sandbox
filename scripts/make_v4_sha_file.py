"""pcb-bq5 item 0d: write tests/data/placement_v4_sha256.json from placement-v4's place-v1 rows."""
import json

rows = [json.loads(line) for line in open("runs/eval/placement-v4-place-v1-p1/place-v1/rows.jsonl")]
d = {r["board"]: r["sha256"]["placed"] for r in rows}
json.dump(d, open("tests/data/placement_v4_sha256.json", "w"), indent=0, sort_keys=True)
print(len(d))
