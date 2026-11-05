"""E364 step 2 launcher: sets the env (gpu-run cannot pass any) and runs e360_lay on RESF."""
import os
import runpy
import sys

os.environ.update(E364_POPSCALE="8000", E348_LOG="1", E360_OUT="runs/builder/e364/job34_resf")
sys.argv = ["router/e360_lay.py", "--arms", "RESF", "--procs", "8"]
runpy.run_path("router/e360_lay.py", run_name="__main__")
