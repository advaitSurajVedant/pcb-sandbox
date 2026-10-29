"""E199 launcher for tools/gpu-run: the 3 arms (control, oracle, random) on PSLab, 120ch and Aleste, at 6 s per connection each
(the e14 budget rule); 9 arms in a pool of 4 (E199_POOL), about 3 h in all.
Run: tools/gpu-run e199-arms uv run python router/e199_launch.py"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.exit(subprocess.call([sys.executable, str(ROOT / "scripts/e199_arms.py"), "all"], cwd=ROOT))
