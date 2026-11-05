"""E360 job: e360_lay.py --arms SW1T,RES on the 34 lay boards.
Launch (not while another job runs): tools/gpu-run e360 uv run python router/e360_job.py"""
import argparse, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parent
ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument("--procs", default="12")
a = ap.parse_args()
subprocess.run([sys.executable, str(R / "e360_lay.py"), "--arms", "SW1T,RES", "--procs", a.procs], check=False)
