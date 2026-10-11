"""print per-replay added/s/deadline for boards of a rows dir (argv: rows dir, name substrings)"""
import json, sys
from pathlib import Path
d = Path(__file__).resolve().parents[1] / "runs/builder/fallback-reach" / sys.argv[1]
for sub in sys.argv[2:]:
    for p in d.glob(f"*{sub}*.json"):
        r = json.loads(p.read_text())
        print(r["board"][:34], "before", r["record_before"], "dl", r.get("deadline_s"))
        for x in r["replays"]:
            print("  ", x["mode"], x.get("added"), x.get("tried"), x.get("routed_fail"), x.get("after"), x.get("s"), x.get("deadline_hit"))
