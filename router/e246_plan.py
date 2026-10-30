"""E246: plan one arm. usage: e246_plan.py DE|S 0|1  -> runs/builder/e246/<arm><flag>/ (plan/, plain_input.*, log)"""
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

R = Path(__file__).resolve().parents[1]
arm, fl = sys.argv[1], sys.argv[2]
src = R / {"DE": "runs/builder/e241DE", "S": "runs/builder/e240S"}[arm]
O = R / ("runs/builder/e246/" + arm + fl)
if O.exists():
    shutil.rmtree(O)
O.mkdir(parents=True)
for f in src.glob("plain_input.*"):
    shutil.copy(f, O)
env = dict(os.environ, E241_MODE=arm)
if fl == "1":
    env["PCB_E246_LEGAL"] = "1"
t = time.time()
try:
    r = subprocess.run(["/usr/bin/python3", str(R / "router/core/spine.py"), str(O), str(R / "runs/builder/e238x/plan/plan.json")],
                       stdout=open(str(O) + ".log", "w"), stderr=subprocess.STDOUT, text=True, timeout=570, env=env)
    print("secs", round(time.time() - t), r.returncode)
except subprocess.TimeoutExpired:
    print("TIMEOUT")
print("\n".join(l[:160] for l in open(str(O) + ".log").read().splitlines()[-8:]))
