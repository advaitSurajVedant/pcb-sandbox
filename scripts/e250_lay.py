"""E250 literal laying. usage: e250_lay.py DE|S [modes=literal_alone,literal]   (plan dir runs/builder/e250/<arm>)"""
import os
import runpy
import sys

arm = sys.argv[1]
modes = sys.argv[2] if len(sys.argv) > 2 else "literal_alone,literal"
d = "runs/builder/e250/" + arm
os.environ["E241_MODE"] = arm
os.environ["E238_DIR"] = d
os.environ["E238_SRC"] = d
os.environ["PCB_E247_LITERAL"] = "1"
sys.argv = ["e238_run.py", modes]
runpy.run_path("scripts/e238_run.py", run_name="__main__")
