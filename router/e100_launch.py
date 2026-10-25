"""E100: arm 0 (v40 alone, rerun), arm 3 (bus core PCB_E091=1 PCB_E096=1, then v40, as E096) and arm 3O (the same core
with each bus forced onto the designer's layer, PCB_E100_ORACLE_LAYER=1 set for that arm only, then v40) on the 3 bus boards. usage: e100_launch.py dry|run
dry: arm 3O only, no Freerouting (pens, steered core, no route)."""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
env = dict(os.environ, PCB_E091="1", PCB_E096="1", PCB_STAGES="1")
mode = sys.argv[1] if len(sys.argv) > 1 else "dry"
cmd = ["/usr/bin/python3", "-m", "router.e077_ceiling", "--arms", "5" if mode == "dry" else "0,3,5", "--tag",
       "e100" + mode, "--boards", "bobc_matrix_clock,clock_cb2,kitspace_120-channel-test-board", "--jobs", "3"]
if mode == "dry":
    cmd.append("--dry")
else:
    cmd.append("--rerun0")
r = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True)
print("\n".join((r.stdout + r.stderr).strip().splitlines()[-15:]))
sys.exit(r.returncode)
