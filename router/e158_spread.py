"""E158 step 1 launcher: runs scripts/e157_run.py main (planner orders side by side). Same args."""
import runpy
import sys
from pathlib import Path

sys.argv[0] = str(Path(__file__).resolve().parents[1] / "scripts/e157_run.py")
runpy.run_path(sys.argv[0], run_name="__main__")
