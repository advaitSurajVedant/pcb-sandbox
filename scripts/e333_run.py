"""E333 step 2: one 5-min session. usage: e333_run.py <board dir name under runs/builder/e332> <plain|whole> <budget_s>
whole = E322_TRUNKS=<board>/kept_all.json, E329_TRUNK_TYPE=normal (movable wires). PCB_E190 unset in both arms."""
import os, shutil, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
key, arm, bud = sys.argv[1], sys.argv[2], sys.argv[3]
src = ROOT / "runs/builder/e332" / key
out = ROOT / "runs/builder/e333" / key / arm
out.mkdir(parents=True, exist_ok=True)
for e in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
    if (src / ("input" + e)).exists():
        shutil.copy(src / ("input" + e), out / ("input" + e))
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]
env = dict(os.environ, PCB_STAGES="1", PCB_WITH_RULES="1")
for k in ("PCB_E190", "PCB_E329", "E322_TRUNKS", "E329_TRUNK_TYPE"):
    env.pop(k, None)
if arm == "whole":
    env.update(E322_TRUNKS=str(src / "kept_all.json"), E329_TRUNK_TYPE="normal")
cmd = ["uv", "run", "python", "-m", "router.fr_keepout", str(out / "input.kicad_pcb"), str(out / "routed.kicad_pcb"), bud, "0"] + FLAGS
with open(out / "log.json", "w") as lo, open(out / "err.log", "w") as er:
    p = subprocess.run(cmd, cwd=ROOT, env=env, stdout=lo, stderr=er)
(out / "done.txt").write_text(str(p.returncode))
if (out / "routed.kicad_pcb").exists():
    for name, sub in (("autopsy", "board"), ("partial", "partial")):
        a = subprocess.run(["uv", "run", "python", "tools/autopsy.py", sub, str(out / "routed.kicad_pcb"), "--input", str(out / "input.kicad_pcb")], cwd=ROOT, capture_output=True, text=True)
        (out / f"{name}.json").write_text(a.stdout)
    a = subprocess.run(["uv", "run", "python", "tools/autopsy.py", "bundles", str(out / "input.kicad_pcb"), "--routed", str(out / "routed.kicad_pcb")], cwd=ROOT, capture_output=True, text=True)
    (out / "bundles.txt").write_text(a.stdout)
