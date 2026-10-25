"""E084 step 2 (b): all board x run x site-score rows, r3 first. Skips rows already done."""
import json
import subprocess
from pathlib import Path

boards = ["kitspace_PSLab", "kitspace_120-channel-test-board", "karabas-nano_karabas-nano-revB", "Aleste-520EX_aleste"]
rows = Path("runs/builder/e084/b/rows.jsonl")
Path("runs/builder/e084/b").mkdir(parents=True, exist_ok=True)
if rows.exists():
    rows.unlink()
for run in ("r3", "r1", "r2"):
    for b in boards:
        for site in ("plain", "learned"):
            subprocess.run(["uv", "run", "python", "scripts/e084_run.py", b, run, site, "500"], timeout=1500)
            print("done", b, run, site, flush=True)
rs = [json.loads(x) for x in rows.read_text().splitlines()]
print(len(rs), "rows")
