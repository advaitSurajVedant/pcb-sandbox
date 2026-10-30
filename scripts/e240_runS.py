"""E240 arm S2 wrapper for e238_run.py (spines checked as laid ribbons, runs/builder/e240S)"""
import os
import runpy
import sys

os.environ["E238_DIR"] = "runs/builder/e240S"
os.environ["E238_SRC"] = "runs/builder/e240S"
sys.argv = ["e238_run.py"] + sys.argv[1:]
runpy.run_path("scripts/e238_run.py", run_name="__main__")
