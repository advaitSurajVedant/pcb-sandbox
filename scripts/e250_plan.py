"""E250: plan one arm with the full plan check and arm F fan. usage: e250_plan.py DE|S -> runs/builder/e250/<arm>/"""
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

R = Path(__file__).resolve().parents[1]
arm = sys.argv[1]
src = R / {"DE": "runs/builder/e241DE", "S": "runs/builder/e240S"}[arm]
O = R / ("runs/builder/e250/" + arm)
if O.exists():
    shutil.rmtree(O)
O.mkdir(parents=True)
for f in src.glob("plain_input.*"):
    shutil.copy(f, O)
env = dict(os.environ, PCB_E250Z=os.environ.get("PCB_E250Z", "1"), E241_MODE=arm, PCB_E248="1", PCB_E250="1", E248_ROUNDS=os.environ.get("E248_ROUNDS", "0"))
flags = sys.argv[2].split(",") if len(sys.argv) > 2 else []
if "dbg2" in flags:
    env["E241_DBG2"] = "1"
if "zdbg" in flags:
    env["E250_ZDBG"] = "1"
if "noz" in flags:
    env["PCB_E250Z"] = "0"
if "dbg" in flags:
    env["E248_DBG"] = "1"
if "leg" in flags:
    env["E250_LEGFILTER"] = "1"
t = time.time()
try:
    r = subprocess.run(["/usr/bin/python3", str(R / "router/core/spine.py"), str(O), str(R / "runs/builder/e238x/plan/plan.json")],
                       stdout=open(str(O) + ".log", "w"), stderr=subprocess.STDOUT, text=True, timeout=570, env=env)
    print("secs", round(time.time() - t), r.returncode)
except subprocess.TimeoutExpired:
    print("TIMEOUT")
print("\n".join([l[:200] for l in open(str(O) + ".log").read().splitlines() if l.startswith("E248_STATS") or "Error" in l or "Trace" in l][-14:]))
