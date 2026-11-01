"""E313 dry: run the L-arm front end with a 1 s budget (no Freerouting) to print the lane hand-off check (board mm vs dsn mm)."""
import os
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "runs/builder/e313/dry2"
D.mkdir(parents=True, exist_ok=True)
B = ROOT / "runs/structure-freeze/dev-v2-rs2/pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator"
for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
    if (B / ("input" + ext)).exists():
        shutil.copy(B / ("input" + ext), D / ("input" + ext))
env = dict(os.environ, E295_CAP="1", E295_TIGHT="1", E308_ARM="B", PCB_STAGES="1", PCB_WITH_RULES="1", PCB_E190="1")
c = ["uv", "run", "python", "-m", "router.fr_keepout", str(D / "input.kicad_pcb"), str(D / "routed.kicad_pcb"), "1", "0",
     "--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--lane-ribbon", "all", "--lane-keep"]
p = subprocess.run(c, cwd=ROOT, env=env, capture_output=True, text=True, timeout=580)
(D / "out.txt").write_text(p.stdout + "\n--ERR--\n" + p.stderr)
print("exit", p.returncode)
for ln in (p.stdout + p.stderr).splitlines():
    if "export check" in ln:
        print(ln[:600])
