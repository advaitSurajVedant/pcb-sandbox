"""E313 step 7 job: P8000 lanes arm L alone (stand-in pads now use the DSN's layer names). Fresh read: run.json is
rewritten by e313_launch at the end; the old one (from job e313b) is removed first so a stale file cannot be read.
--dry prints the command. Launch: tools/gpu-run e313c uv run python router/e313c_job.py"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
cmd = ["uv", "run", "python", "router/e313_launch.py", "L"]
if "--dry" in sys.argv:
    print(" ".join(cmd))
    sys.exit(0)
(ROOT / "runs/builder/e313/L/run.json").unlink(missing_ok=True)
sys.exit(subprocess.call(cmd, cwd=ROOT))
