"""One job for E313 + E311: router/e313_launch.py (P8000 arms L and C, 2 workers) beside router/e311_launch.py
(--jobs nproc-2). --dry prints the commands."""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
jobs = max(1, (os.cpu_count() or 4) - 2)
cmds = [["uv", "run", "python", "router/e313_launch.py"], ["uv", "run", "python", "router/e311_launch.py", "--jobs", str(jobs)]]
if "--dry" in sys.argv:
    for c in cmds:
        print(" ".join(c))
    sys.exit(0)
ps = [subprocess.Popen(c, cwd=ROOT) for c in cmds]
sys.exit(max(p.wait() for p in ps))
