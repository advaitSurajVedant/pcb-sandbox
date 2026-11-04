import os, sys, runpy
os.environ["E346_ARM"] = "P2"
sys.argv = ["e346_split.py"]
runpy.run_path("scripts/e346_split.py", run_name="__main__")
