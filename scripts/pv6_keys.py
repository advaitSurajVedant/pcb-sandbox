import json
from pathlib import Path
R = Path(__file__).resolve().parent.parent
base = R / "runs/eval/placement-v4-place-v2-e7-r2/place-v2"
for l in (base / "rows.jsonl").read_text().splitlines():
    r = json.loads(l)
    if r["board"] == "clock_cb2":
        for k, v in r.items():
            print(k, str(v)[:110])
print(sorted(p.name for p in base.glob("*.json")))
