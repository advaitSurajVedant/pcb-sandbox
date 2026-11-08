"""E420 s1 driver: runs the ladder on the three boards in turn. usage: python3 scripts/e420_run.py"""
import subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
(ROOT / "runs/builder/e420").mkdir(parents=True, exist_ok=True)
for b in ("nunchuk", "poncho", "pslab"):
    with open(ROOT / ("runs/builder/e420/%s.log" % b), "w") as f:
        subprocess.run(["uv", "run", "python", "scripts/e420_ladder.py", b], cwd=ROOT, stdout=f, stderr=subprocess.STDOUT, timeout=3600)
