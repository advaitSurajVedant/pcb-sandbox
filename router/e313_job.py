"""One job (12 workers at most): P8000 arm L alone (budget 2178; lane-lay limit now a share of the budget) + E315 step 1 Aleste
ceiling (e227_job, designer copper of the bundle nets fixed, arm FIX) + E311's 38 layouts at --jobs 9. --dry prints the commands.
Launch: tools/gpu-run e313-lanes uv run python router/e313_job.py"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
cmds = [["uv", "run", "python", "router/e313_launch.py", "L"],
        ["uv", "run", "python", "router/e227_job.py", "--boards", "a", "--arms", "FIX", "--jobs", "1", "--out", "runs/builder/e315"],
        ["uv", "run", "python", "router/e311_launch.py", "--jobs", "9"]]
if "--dry" in sys.argv:
    for c in cmds:
        print(" ".join(c))
    sys.exit(0)
ps = [subprocess.Popen(c, cwd=ROOT) for c in cmds]
sys.exit(max(p.wait() for p in ps))
