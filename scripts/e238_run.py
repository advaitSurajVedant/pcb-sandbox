"""E238 step 1: run the E237 trace test with the narrow flag on. usage: e238_run.py <mode alone|sequence> [clr_scale]"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

R = Path(__file__).resolve().parents[1]
O = R / "runs/builder/e238"
O.mkdir(parents=True, exist_ok=True)
S = R / "runs/builder/e237"
if not (O / "plan").exists():
    shutil.copytree(S / "plan", O / "plan")
    for f in S.glob("plain_input.*"):
        shutil.copy(f, O)
env = dict(os.environ, E238_EPS=sys.argv[3] if len(sys.argv) > 3 else "0.5",PCB_CORE_NARROW="1", E238_PITCH="0.5")
sc = sys.argv[2] if len(sys.argv) > 2 else "1.0"
r = subprocess.run(["/usr/bin/python3", str(R / "router/e237_trace.py"), str(O), sc, sys.argv[1]], env=env,
                   capture_output=True, text=True, timeout=570)
print(r.stdout[-600:], r.stderr[-800:])
