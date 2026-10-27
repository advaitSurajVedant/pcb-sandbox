"""E181 launcher: plan-only arm (e181p) at the e14 time, out runs/e143/e181-e181p/."""
import os, runpy, sys
os.environ["E161_OUT"] = "e181"
os.environ.setdefault("E161_RATE6", "1")
sys.argv = ["router/e143_launch.py"] + sys.argv[1:]
runpy.run_path("router/e143_launch.py", run_name="__main__")
