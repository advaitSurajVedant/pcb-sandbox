"""Launcher: tools/gpu-run e120-env uv run python router/learn/restore/run_env.py [boards=20] [decisions=6] [cap_s=900] [workers=16]"""
import runpy
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[3]
sys.argv = [str(root / "scripts/e120_env.py")] + sys.argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")
