"""E284 s1 (from e279_run2): tag off|all|gated. E278 step 4: route alone_in with Router v40 flags (+ --lane-ribbon when tag is on), same seed.
usage: python3 scripts/e278_run.py <board-prefix> <on|off> [budget_s] -> runs/builder/e279/c/<board>/<tag>/routed.kicad_pcb"""
import os, shutil, subprocess, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
V40 = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
       "--dangling-clean", "--power-pour-after", "--retry-left"]
pre, tag = sys.argv[1], sys.argv[2]
budget = sys.argv[3] if len(sys.argv) > 3 else "360"
src = next(p for p in (ROOT / "runs/builder/e270").iterdir() if pre in p.name) / "s0"
d = ROOT / "runs/builder/e284/d" / pre / tag
d.mkdir(parents=True, exist_ok=True)
shutil.copy(src / "alone_in.kicad_pcb", d / "alone_in.kicad_pcb")
for ext in (".kicad_pro", ".kicad_dru"):
    if (src / ("alone_in" + ext)).exists():
        shutil.copy(src / ("alone_in" + ext), d / ("alone_in" + ext))
env = {k: v for k, v in os.environ.items() if k != "DISPLAY"}
env["PCB_STAGES"] = "1"
t0 = time.time()
cmd = ["uv", "run", "python", "-m", "router.fr_keepout", str(d / "alone_in.kicad_pcb"), str(d / "routed.kicad_pcb"), budget, "0"] + V40
if tag == "nowires":
    env["E278_NOWIRES"] = "1"
if tag == "gap":
    env["E278_GAPX"] = "1.0"
if tag == "all":
    cmd += ["--lane-ribbon", "all"]
elif tag == "gated":
    cmd += ["--lane-ribbon", "gated", "--lane-gate", str(ROOT / "runs/builder/e284" / (pre + "_gate.json"))]
r = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT, env=env)
(d / "run.log").write_text(r.stdout[-6000:] + "\n" + r.stderr[-4000:])
print(pre, tag, r.returncode, round(time.time() - t0), flush=True)
