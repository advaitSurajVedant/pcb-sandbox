"""E243 part A: trace test mode ALONE for arms DE and S. usage: e243_alone.py DE|S"""
import os, runpy, sys
arm = sys.argv[1]
d = {"DE": "runs/builder/e241DE", "S": "runs/builder/e240S"}[arm]
os.environ["E241_MODE"] = arm
os.environ["E238_DIR"] = d
os.environ["E238_SRC"] = d
sys.argv = ["e238_run.py", "alone"]
runpy.run_path("scripts/e238_run.py", run_name="__main__")
