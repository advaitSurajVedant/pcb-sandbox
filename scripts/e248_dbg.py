import os, runpy, sys
os.environ["E240_ONLY"] = "2"
os.environ["E248_DBG"] = "1"
sys.argv = ["e248_plan.py", "DE"]
runpy.run_path("scripts/e248_plan.py", run_name="__main__")
