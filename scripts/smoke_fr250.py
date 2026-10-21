"""Run budget_fast.py on one board with PCB_FREEROUTING_VERSION=2.5.0 (smoke, pcb-b90l)."""
import os
import subprocess
import sys

env = dict(os.environ, PCB_FREEROUTING_VERSION="2.5.0")
cmd = ["uv", "run", "python", "router/fr_keepout/budget_fast.py",
       "runs/builder/pcb-b90l/smoke.jsonl", "--budget-s", "120", "--workers", "1",
       "--src-root", "runs/builder/pcb-n67j/cases_e10", "--boards", "mppt-2420"]
sys.exit(subprocess.call(cmd, env=env))
