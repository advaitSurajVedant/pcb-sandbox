"""v61 step 3: 1-min session on karabas-nano with the plan looked up from data/trunks (PCB_E329=1, no explicit plan file)."""
import os, shutil, subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
src = ROOT / "runs/builder/e332/karabas-nano_karabas-nano-revB"
out = ROOT / "runs/builder/e329v61/karabas"
out.mkdir(parents=True, exist_ok=True)
for e in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
    if (src / ("input" + e)).exists():
        shutil.copy(src / ("input" + e), out / ("input" + e))
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]
env = dict(os.environ, PCB_STAGES="1", PCB_WITH_RULES="1", PCB_E329="1")
for k in ("E322_TRUNKS", "E329_TRUNK_TYPE", "E329_PLAN_DIR"):
    env.pop(k, None)
cmd = ["uv", "run", "python", "-m", "router.fr_keepout", str(out / "input.kicad_pcb"), str(out / "routed.kicad_pcb"), "150", "0"] + FLAGS
with open(out / "log.json", "w") as lo, open(out / "err.log", "w") as er:
    p = subprocess.run(cmd, cwd=ROOT, env=env, stdout=lo, stderr=er)
print("exit", p.returncode)
