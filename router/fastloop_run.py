"""Thin entry so tools/gpu-run (router/ or eval/ scripts only) can start scripts/fastloop.py."""
import runpy
import sys
from pathlib import Path

sys.argv[0] = str(Path(__file__).resolve().parents[1] / "scripts/fastloop.py")
runpy.run_path(sys.argv[0], run_name="__main__")
