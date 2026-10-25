"""E100: arm 0 (v40 alone, rerun), arm 3 (bus core PCB_E091=1 PCB_E096=1, then v40, as E096) and arm 3O (the same core
with each bus forced onto the designer's layer, PCB_E100_ORACLE_LAYER=1 set for that arm only, then v40) on the 3 bus boards.
E104: arm 3OS (arm 3O + E103 pad vias + E104 staggered fan-out), arm number 6.
usage: e100_launch.py dry|run|dry3os|run3os|dry106|run106
E106: dry106 / run106 = arms FO (7) and TR (8): the designer's bus copper in / outside the pad fan-out zones.
dry: arm 3O only, no Freerouting (pens, steered core, no route). dry3os: arm 3OS only, no Freerouting.
run3os: arm 3OS only, routed with v40's Freerouting step (compare against runs/builder/e077/e100run.json)."""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
env = dict(os.environ, PCB_E091="1", PCB_E096="1", PCB_STAGES="1")
mode = sys.argv[1] if len(sys.argv) > 1 else "dry"
arms = {"dry": "5", "run": "0,3,5", "dry3os": "6", "run3os": "6", "dry106": "7,8", "run106": "7,8"}[mode]
cmd = ["/usr/bin/python3", "-m", "router.e077_ceiling", "--arms", arms, "--tag",
       ("e106" if "106" in mode else "e104" if "3os" in mode else "e100") + mode, "--boards",
       "bobc_matrix_clock,clock_cb2,kitspace_120-channel-test-board", "--jobs", "3"]
if mode.startswith("dry"):
    cmd.append("--dry")
elif mode == "run":
    cmd.append("--rerun0")
r = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True)
print("\n".join((r.stdout + r.stderr).strip().splitlines()[-15:]))
sys.exit(r.returncode)
