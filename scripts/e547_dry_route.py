"""E547 dry run: the LOCKED input through the real v71 command with a short budget (90 s), to see whether the fixed copper
survives DSN->SES->import. Output: runs/builder/e547/dry/. usage: uv run python scripts/e547_dry_route.py [budget_s]"""
import os, shutil, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
E = ROOT / "runs/builder/e547"
SRC = ROOT / "runs/eval/fr-keepout@v71-e14-t1/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB/s0"
wd = E / "dry"
shutil.rmtree(wd, ignore_errors=True)
wd.mkdir(parents=True)
shutil.copy(E / "locked.kicad_pcb", wd / "input.kicad_pcb")
for e in ("kicad_pro", "kicad_dru"):
    shutil.copy(SRC / ("input." + e), wd / ("input." + e))
bud = sys.argv[1] if len(sys.argv) > 1 else "90"
env = dict(os.environ, PCB_STAGES="1", PCB_FIN_STATIC="1", PCB_E190="1", PCB_E329="1", E329_PLAN_DIR=str(ROOT / "data/trunks"))
flags = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]
argv = ["uv", "run", "python", "-m", "router.fr_keepout.v71", str(wd / "input.kicad_pcb"), str(wd / "routed.kicad_pcb"), bud, "0"] + flags
with open(wd / "log.txt", "w") as lg:
    r = subprocess.run(argv, cwd=ROOT, env=env, stdout=lg, stderr=subprocess.STDOUT, timeout=1500)
print("exit", r.returncode, (wd / "routed.kicad_pcb").exists())
