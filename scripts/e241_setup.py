"""E240: fresh arm dir runs/builder/e241DE from E239's inputs, then run the spine planner on it (log: runs/builder/e241DE.log)"""
import shutil
import subprocess
import sys
import time
from pathlib import Path

R = Path(__file__).resolve().parents[1]
O = R / "runs/builder/e241DE"
if O.exists():
    shutil.rmtree(O)
O.mkdir(parents=True)
for f in (R / "runs/builder/e239S").glob("plain_input.*"):
    shutil.copy(f, O)
import os
os.environ.setdefault("E241_MODE", "DE")
os.environ.setdefault("E241_DBG", "1")
os.environ.setdefault("E241_DBG2", "")
if len(sys.argv) > 1:
    os.environ["E240_ONLY"] = sys.argv[1]
t = time.time()
try:
    r = subprocess.run([sys.executable, str(R / "router/core/spine.py"), str(O), str(R / "runs/builder/e238x/plan/plan.json")],
                       stdout=open(str(O) + ".log", "w"), stderr=subprocess.STDOUT, text=True, timeout=500)
    print("secs", round(time.time() - t), r.returncode)
except subprocess.TimeoutExpired:
    print("TIMEOUT")
print("\n".join(l[:200] for l in open(str(O) + ".log").read().splitlines()[-18:]))
