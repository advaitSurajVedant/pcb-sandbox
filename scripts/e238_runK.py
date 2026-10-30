"""arm K wrapper for e238_run.py: usage e238_runK.py <same args as e238_run>"""
import os
import runpy
import sys

os.environ["E238_DIR"] = "runs/builder/e238K"
os.environ["E238_SRC"] = "runs/builder/e236/K"
sys.argv = ["e238_run.py"] + sys.argv[1:]
runpy.run_path("scripts/e238_run.py", run_name="__main__")
