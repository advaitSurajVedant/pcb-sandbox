"""pcb-bq5 item 0: placer at HEAD with state 0's flags vs sha256.placed in placement-v4's place-v1 rows."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
rows = [json.loads(line) for line in open(ROOT / "runs/eval/placement-v4-place-v1-p1/place-v1/rows.jsonl")]
out = ROOT / "runs/builder/joint-search-v2-pair/repro"
out.mkdir(parents=True, exist_ok=True)
eq, bad = 0, []
for r in rows:
    b = r["board"]
    src = ROOT / "data/boards/placement" / b
    o = out / (b + ".kicad_pcb")
    subprocess.run([sys.executable, "-m", "router.place.placer", str(src / "input.kicad_pcb"), str(src / "fixed.json"),
                    str(o), "--budget-s", "300", "--channel", "1", "--spread", "2"],
                   cwd=ROOT, capture_output=True, text=True)
    h = hashlib.sha256(o.read_bytes()).hexdigest() if o.is_file() else None
    if h == r["sha256"]["placed"]:
        eq += 1
    else:
        bad.append(b)
print(json.dumps({"n": len(rows), "equal": eq, "others": bad}))
