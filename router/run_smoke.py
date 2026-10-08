"""Bootstrap so tools/gpu-run can start eval.run_suite (pcb-260; remove when pcb-jko lands)."""
import os
import runpy
import sys

sys.path.insert(0, os.getcwd())
sys.argv = ["run_suite"] + sys.argv[1:]
runpy.run_module("eval.run_suite", run_name="__main__")
