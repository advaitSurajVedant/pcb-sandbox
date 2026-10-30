"""E239 arm S wrapper for e238_run.py (our own spines, runs/builder/e239S)"""
import os
import runpy
import sys

os.environ["E238_DIR"] = "runs/builder/e239S"
os.environ["E238_SRC"] = "runs/builder/e239S"
sys.argv = ["e238_run.py"] + sys.argv[1:]
runpy.run_path("scripts/e238_run.py", run_name="__main__")
