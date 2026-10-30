"""E246 laying. usage: e246_lay.py DE|S 0|1 alone|sequence [foot]   (plan dir runs/builder/e246/<arm><flag>; foot = PCB_E244_FOOT=1)"""
import os
import runpy
import sys

arm, fl, mode = sys.argv[1:4]
d = "runs/builder/e246/" + arm + fl
os.environ["E241_MODE"] = arm
os.environ["E238_DIR"] = d
os.environ["E238_SRC"] = d
if len(sys.argv) > 4 and sys.argv[4] == "foot":
    os.environ["PCB_E244_FOOT"] = "1"
    sys.argv = ["e238_run.py", mode, "1.0", "0.5", "-", "0", "0", "E246_TAG:foot"]
else:
    sys.argv = ["e238_run.py", mode]
runpy.run_path("scripts/e238_run.py", run_name="__main__")
