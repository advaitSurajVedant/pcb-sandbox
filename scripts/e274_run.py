"""E274: route alone_in.kicad_pcb with Router v40 flags, on/off --narrow-ribbon, same seed -> runs/builder/e274/<board>/<tag>/routed.kicad_pcb.
usage: python3 scripts/e274_run.py <board-prefix> <on|off> [budget_s]"""
import os, shutil, subprocess, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
V40 = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
       "--dangling-clean", "--power-pour-after", "--retry-left"]
pre, tag = sys.argv[1], sys.argv[2]
budget = sys.argv[3] if len(sys.argv) > 3 else "540"
src = next(p for p in (ROOT / "runs/builder/e270").iterdir() if pre in p.name) / "s0"
d = ROOT / "runs/builder/e274" / src.parent.name / tag
d.mkdir(parents=True, exist_ok=True)
shutil.copy(src / "alone_in.kicad_pcb", d / "alone_in.kicad_pcb")
for ext in (".kicad_pro", ".kicad_dru"):
    if (src / ("alone_in" + ext)).exists():
        shutil.copy(src / ("alone_in" + ext), d / ("alone_in" + ext))
env = {k: v for k, v in os.environ.items() if k != "DISPLAY"}
env["PCB_STAGES"] = "1"
t0 = time.time()
cmd = ["uv", "run", "python", "-m", "router.fr_keepout", str(d / "alone_in.kicad_pcb"), str(d / "routed.kicad_pcb"), budget, "0"] + V40
if tag == "on":
    cmd.append("--narrow-ribbon")
r = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT, env=env)
(d / "run.log").write_text(r.stdout[-6000:] + "\n" + r.stderr[-4000:])
print(src.parent.name, tag, r.returncode, round(time.time() - t0), flush=True)
