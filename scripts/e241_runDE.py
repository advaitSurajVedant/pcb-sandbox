"""E241 DE: trace test wrapper (runs/builder/e241DE)"""
import os, runpy, sys
os.environ["E238_DIR"] = "runs/builder/e241DE"
os.environ["E238_SRC"] = "runs/builder/e241DE"
sys.argv = ["e238_run.py"] + sys.argv[1:]
runpy.run_path("scripts/e238_run.py", run_name="__main__")
