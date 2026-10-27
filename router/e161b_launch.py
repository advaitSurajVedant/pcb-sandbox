"""E161 step 4 relaunch: sets E161_OUT=e161b and E161_RATE6=1 (as the first job), then runs e143_launch with the args."""
import os, runpy, sys
os.environ["E161_OUT"] = "e161b"
os.environ.setdefault("E161_RATE6", "1")
sys.argv = ["router/e143_launch.py"] + sys.argv[1:]
runpy.run_path("router/e143_launch.py", run_name="__main__")
