"""E329: Aleste, trunks from E322 lay as movable wires (arm U: E329_TRUNK_TYPE=normal).
usage: e329_run.py <outdir> <budget_s> [fix|normal]"""
import os, shutil, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
out, bud, ty = Path(sys.argv[1]), sys.argv[2], (sys.argv[3] if len(sys.argv) > 3 else "normal")
if not out.is_absolute():
    out = ROOT / out
out.mkdir(parents=True, exist_ok=True)
src = ROOT / "runs/structure-freeze/dev-v2-rs2/pcbench__Aleste-520EX_aleste"
for e in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
    if (src / ("input" + e)).exists():
        shutil.copy(src / ("input" + e), out / ("input" + e))
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]
env = dict(os.environ, PCB_STAGES="1", PCB_E190="1", PCB_WITH_RULES="1", E329_TRUNK_TYPE=ty,
           E322_TRUNKS=str(ROOT / "runs/builder/e322_s3/kept.json"))
cmd = ["uv", "run", "python", "-m", "router.fr_keepout", str(out / "input.kicad_pcb"),
       str(out / "routed.kicad_pcb"), bud, "0"] + FLAGS
with open(out / "log.json", "w") as lo, open(out / "err.log", "w") as er:
    p = subprocess.run(cmd, cwd=ROOT, env=env, stdout=lo, stderr=er)
(out / "done.txt").write_text(str(p.returncode))
# post: partial score + autopsy causes + side-by-side length (as E322 s6)
if (out / "routed.kicad_pcb").exists():
    for name, sub in (("autopsy", "board"), ("partial", "partial")):
        a = subprocess.run(["uv", "run", "python", "tools/autopsy.py", sub, str(out / "routed.kicad_pcb"), "--input",
                            str(out / "input.kicad_pcb")], cwd=ROOT, capture_output=True, text=True)
        (out / f"{name}.json").write_text(a.stdout)
    a = subprocess.run(["uv", "run", "python", "tools/autopsy.py", "bundles", str(out / "input.kicad_pcb"), "--routed",
                        str(out / "routed.kicad_pcb")], cwd=ROOT, capture_output=True, text=True)
    (out / "bundles.txt").write_text(a.stdout)
