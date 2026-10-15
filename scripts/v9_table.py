"""print runs/builder/placement-v9/step2.json compactly; waits until 10 rows (arg --wait)."""
import json
import sys
import time
from pathlib import Path

p = Path(__file__).resolve().parent.parent / "runs/builder/placement-v9/step2.json"
while "--wait" in sys.argv:
    try:
        if len(json.loads(p.read_text())) >= 10:
            break
    except Exception:
        pass
    time.sleep(10)
for r in sorted(json.loads(p.read_text()), key=lambda r: (r["board"], r["on"])):
    print(r["board"][:22], r["on"], r.get("T0"), r.get("T1"), r.get("T2"), r.get("T3"), r.get("error", "")[:60], r["wall_s"])
