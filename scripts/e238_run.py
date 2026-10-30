"""E238 step 1: run the E237 trace test with the narrow flag on. usage: e238_run.py <mode alone|sequence> [clr_scale]"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

R = Path(__file__).resolve().parents[1]
O = R / os.environ.get("E238_DIR", "runs/builder/e238")
O.mkdir(parents=True, exist_ok=True)
S = R / os.environ.get("E238_SRC", "runs/builder/e237")
if not (O / "plan").exists():
    shutil.copytree(S / "plan", O / "plan")
    for f in S.glob("plain_input.*"):
        shutil.copy(f, O)
env = dict(os.environ, E238_EPS=sys.argv[3] if len(sys.argv) > 3 else "0.5",PCB_CORE_NARROW="1", E238_PITCH="0.5", E238_DIAG="1",
           **({"E238_OWN": sys.argv[4]} if len(sys.argv) > 4 and sys.argv[4] != "-" else {}),
           E238_WS=sys.argv[5] if len(sys.argv) > 5 else "0", E238_CORR=sys.argv[6] if len(sys.argv) > 6 else "0")
for a_ in sys.argv[7:]:   # extra KEY=VALUE settings
    k_, v_ = a_.split(":", 1)
    env[k_] = v_
sc = sys.argv[2] if len(sys.argv) > 2 else "1.0"
r = subprocess.run(["/usr/bin/python3", str(R / "router/e237_trace.py"), str(O), sc, sys.argv[1]], env=env,
                   capture_output=True, text=True, timeout=570)
(O / 'last_stdout.txt').write_text(r.stdout)
print(r.stdout[-300:], r.stderr[-800:])
