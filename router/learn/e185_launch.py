"""Launcher so tools/gpu-run accepts the E185 via-cost job (gpu-run only starts scripts under router/ or eval/)."""
import runpy
import sys

if __name__ == "__main__":
    sys.argv = ["scripts/e185_viacost.py"] + sys.argv[1:]
    runpy.run_path("scripts/e185_viacost.py", run_name="__main__")
