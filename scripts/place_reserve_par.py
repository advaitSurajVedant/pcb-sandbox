"""pcb-bqd: run place_reserve.py route for each board in parallel, pinned to CPUs 8-15,24-31. usage: BOARD..."""
import os
import subprocess
import sys
from pathlib import Path

R = Path(__file__).resolve().parent.parent
os.sched_setaffinity(0, set(range(8, 16)) | set(range(24, 32)))
ps = [subprocess.Popen(["uv", "run", "python", str(R / "scripts/place_reserve.py"), "route", b], cwd=R) for b in sys.argv[1:]]
print([p.wait() for p in ps])
