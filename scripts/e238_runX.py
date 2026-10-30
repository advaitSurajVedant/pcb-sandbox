"""exact-coordinate designer plan wrapper for e238_run.py"""
import os
import runpy
import sys

os.environ["E238_DIR"] = "runs/builder/e238x"
os.environ["E238_SRC"] = "runs/builder/e238x"
sys.argv = ["e238_run.py"] + sys.argv[1:]
runpy.run_path("scripts/e238_run.py", run_name="__main__")
