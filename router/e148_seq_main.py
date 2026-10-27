import os, sys, runpy
os.environ["PCB_E148_SEQ"] = "1"
os.environ["PCB_PLAN_MARGIN_MM"] = "0"
sys.argv = ["router/e143_launch.py", "--jobs", "runs/builder/e148/jobs_seq.json", "2"]
runpy.run_path("router/e143_launch.py", run_name="__main__")
