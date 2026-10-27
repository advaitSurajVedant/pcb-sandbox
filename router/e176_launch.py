"""E176 step 2 launcher: the e161 plan path (mask-margin planner, PCB_PLAN_MASK=1 default) at the e14 board time; out runs/e143/e176-e161/."""
import os, runpy, sys
os.environ["E161_OUT"] = "e176"
os.environ.setdefault("E161_RATE6", "1")
sys.argv = ["router/e143_launch.py"] + sys.argv[1:]
runpy.run_path("router/e143_launch.py", run_name="__main__")
