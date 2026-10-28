"""Launcher so tools/gpu-run accepts the E194 data job (gpu-run only starts scripts under router/ or eval/).
usage: e194_launch.py run [P=12] [REPS=3]   (plan first: scripts/e194_data.py plan)"""
import runpy
import sys

if __name__ == "__main__":
    sys.argv = ["scripts/e194_data.py"] + sys.argv[1:]
    runpy.run_path("scripts/e194_data.py", run_name="__main__")
