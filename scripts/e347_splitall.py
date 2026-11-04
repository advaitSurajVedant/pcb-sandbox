import os, sys, runpy
arm = sys.argv[1]
os.environ["E346_ARM"] = arm
sys.argv = ["e346_split.py"]
runpy.run_path("scripts/e346_split.py", run_name="__main__")
