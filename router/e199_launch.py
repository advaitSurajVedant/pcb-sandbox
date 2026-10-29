"""E199 launcher for tools/gpu-run: the 3 arms (control, oracle, random) on PSLab, 120ch and Aleste, at 6 s per connection each
(the e14 budget rule; ~11 h in all: PSLab 3x34 min, 120ch 3x25 min, Aleste 3x2.7 h). Out: runs/builder/e199/arms.json.
Run: tools/gpu-run e199-arms uv run python router/e199_launch.py"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.exit(subprocess.call([sys.executable, str(ROOT / "scripts/e199_arms.py"), "all"], cwd=ROOT))
