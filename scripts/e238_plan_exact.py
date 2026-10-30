"""E238 step 3: designer-path plan with exact coordinates into runs/builder/e238x. usage: e238_plan_exact.py"""
import os
import runpy
import sys

os.environ["E238_KEYP"] = "3"
sys.argv = ["e237_plan.py", "runs/builder/e238x"]
runpy.run_path("router/e237_plan.py", run_name="__main__")
