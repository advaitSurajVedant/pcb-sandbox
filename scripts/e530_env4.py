import json
from pathlib import Path
R = Path(__file__).resolve().parents[1]
for ln in open(R / "runs/eval/fr-keepout@v70-e14-t1/dev-v2-rs2/results.jsonl"):
    if "karabas" in ln[:400]:
        d = json.loads(ln)
        t = d["tiers"]
        print(json.dumps(t)[:900])
        print(json.dumps(d["candidate_info"])[:300])
