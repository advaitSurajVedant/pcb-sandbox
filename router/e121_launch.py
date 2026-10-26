"""E121: arm 0 (v40 alone) and arm 3 (bus core with all sealed pads' in-pad vias placed first, then v40) on the
120-channel board. Run: tools/gpu-run e121-handoff uv run python router/e121_launch.py run
usage: e121_launch.py dry|run|run-hint (from the repo root)"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
env = dict(os.environ, PCB_E091="1", PCB_E096="1", PCB_E119="1", PCB_E121="1", PCB_STAGES="1",
           PCB_CORE_EXP_MULT="16")
env.pop("PCB_E119_DES", None)
mode = sys.argv[1] if len(sys.argv) > 1 else "dry"
if mode.endswith("-hint"):  # oracle mode (designer's via spots): not a legal result
    env["PCB_E119_DES"] = os.path.join(ROOT, "runs/builder/e077/e106run106/kitspace_120-channel-test-board/arm8/input.kicad_pcb")
    mode = mode[:-5]
cmd = ["/usr/bin/python3", "-m", "router.e077_ceiling", "--arms", "0,3", "--tag", "e121" + ("run" if mode != "dry" else "dry"),
       "--boards", "kitspace_120-channel-test-board", "--jobs", "2"]
if mode == "dry":
    cmd.append("--dry")
else:
    cmd.append("--rerun0")
r = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True)
print("\n".join((r.stdout + r.stderr).strip().splitlines()[-15:]))
sys.exit(r.returncode)
