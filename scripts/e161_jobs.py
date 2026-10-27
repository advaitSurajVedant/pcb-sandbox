import json, sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]
(root / "runs/builder/e161").mkdir(parents=True, exist_ok=True)
bs = ["AmpOne_dev-AmpOne", "ThinkerShield_ThinkerShield", "tiny-8088_Computer"]
if len(sys.argv) > 1:
    bs = [b for b in bs if b.startswith(sys.argv[1])]
json.dump([["e161", b] for b in bs], open(root / "runs/builder/e161/dry_jobs.json", "w"))
