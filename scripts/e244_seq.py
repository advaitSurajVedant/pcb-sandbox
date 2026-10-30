"""E244 step2 Part B: sequence run of one arm with the footprint flag. usage: e244_seq.py DE|S on|off"""
import os, runpy, sys
arm, fl = sys.argv[1], sys.argv[2]
src = {"DE": "runs/builder/e241DE", "S": "runs/builder/e240S"}[arm]
os.environ["E241_MODE"] = arm
os.environ["E238_DIR"] = "runs/builder/e244" + arm + fl
os.environ["E238_SRC"] = src
if fl == "on":
    os.environ["PCB_E244_FOOT"] = "1"
sys.argv = ["e238_run.py", "sequence"]
runpy.run_path("scripts/e238_run.py", run_name="__main__")
