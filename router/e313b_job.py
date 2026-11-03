"""E313 step 5 job (12 workers at most): P8000 arm L (lane lay now A* with a pop cap, ~200 s instead of >500 s) +
E311's layouts at --jobs 9 (skips those routed) + the Aleste FIX arm only if its run.json is missing or older than 07:05:29 on 11-03.
--dry prints the commands. Launch: tools/gpu-run e313b uv run python router/e313b_job.py"""
import datetime
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
cmds = [["uv", "run", "python", "router/e313_launch.py", "L"],
        ["uv", "run", "python", "router/e311_launch.py", "--jobs", "9"]]
rj = ROOT / "runs/builder/e315/a_FIX/run.json"
cut = datetime.datetime(2026, 11, 3, 7, 5, 29).timestamp()
if not rj.exists() or rj.stat().st_mtime < cut:
    cmds.append(["uv", "run", "python", "router/e227_job.py", "--boards", "a", "--arms", "FIX", "--jobs", "1", "--out", "runs/builder/e315"])
cmds.append(["uv", "run", "python", "router/e317_train.py", "--threads", "2", "--sizes", "50,100,all"])  # E317: ~190 train boards per fold, so 200 = all
if "--dry" in sys.argv:
    for c in cmds:
        print(" ".join(c))
    sys.exit(0)
ps = [subprocess.Popen(c, cwd=ROOT) for c in cmds]
sys.exit(max(p.wait() for p in ps))
