"""E098: arm 0 (v40 alone, rerun), arm 3 (bus core PCB_E091=1 PCB_E096=1, then v40, as E096) and arm 3L (the same core
steered by the corridor network, w = PCB_E098_W default 3, then v40) on the 3 bus boards. usage: e098_launch.py dry|run
dry: arm 3L only, no Freerouting (pens, steered core, no route)."""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
env = dict(os.environ, PCB_E091="1", PCB_E096="1", PCB_STAGES="1", PCB_E098_W=os.environ.get("PCB_E098_W", "3"))
mode = sys.argv[1] if len(sys.argv) > 1 else "dry"
cmd = ["/usr/bin/python3", "-m", "router.e077_ceiling", "--arms", "4" if mode == "dry" else "0,3,4", "--tag",
       "e098" + mode, "--boards", "bobc_matrix_clock,clock_cb2,kitspace_120-channel-test-board", "--jobs", "3"]
if mode == "dry":
    cmd.append("--dry")
else:
    cmd.append("--rerun0")
r = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True)
print("\n".join((r.stdout + r.stderr).strip().splitlines()[-15:]))
sys.exit(r.returncode)
