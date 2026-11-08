"""E432: run v63 flags on 120-channel at a mask floor. usage: e432_run.py <floor_mm> <budget_s>; out runs/builder/e432/f<floor>/"""
import os, shutil, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]
fl, bud = sys.argv[1], sys.argv[2]
src = R / "runs/eval/fr-keepout@v63-e14-c1/dev-v2-rs2/pcbench__kitspace_120-channel-test-board/s0"
wd = R / "runs/builder/e432" / ("f" + fl)
shutil.rmtree(wd, ignore_errors=True); wd.mkdir(parents=True)
for e in ("kicad_pcb", "kicad_pro", "kicad_dru"):
    if (src / ("input." + e)).exists(): shutil.copy(src / ("input." + e), wd / ("input." + e))
FL = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal", "--dangling-clean", "--power-pour-after", "--retry-left"]
env = dict(os.environ, PCB_E190="1", PCB_E329="1", E329_PLAN_DIR=str(R / "data/trunks"), PCB_STAGES="1", E432_FLOOR=fl)
with open(wd / "log.txt", "w") as lg:
    subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout", str(wd / "input.kicad_pcb"), str(wd / "routed.kicad_pcb"), bud, "0"] + FL, cwd=R, env=env, stdout=lg, stderr=subprocess.STDOUT, timeout=float(bud) * 1.3 + 300)
