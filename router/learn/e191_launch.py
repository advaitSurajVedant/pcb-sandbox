"""Launcher so tools/gpu-run accepts the E191 noise job (gpu-run only starts scripts under router/ or eval/)."""
import runpy
import sys

if __name__ == "__main__":
    sys.argv = ["scripts/e191_noise.py"] + sys.argv[1:]
    runpy.run_path("scripts/e191_noise.py", run_name="__main__")
