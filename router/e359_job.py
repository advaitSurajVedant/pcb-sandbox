"""E359 job: (1) e359_lay.py --arms SRT,SW1T on the 34 boards, (2) e358_launch.py (E358 oracle run), in series.
Launch: tools/gpu-run e359 uv run python router/e359_job.py"""
import argparse, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parent
ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument("--procs", default="12")
ap.add_argument("--skip-lay", action="store_true")
ap.add_argument("--skip-e358", action="store_true")
a = ap.parse_args()
if not a.skip_lay:
    subprocess.run([sys.executable, str(R / "e359_lay.py"), "--arms", "SRT,SW1T", "--procs", a.procs], check=False)
if not a.skip_e358:
    subprocess.run([sys.executable, str(R / "e358_launch.py")], check=False)
