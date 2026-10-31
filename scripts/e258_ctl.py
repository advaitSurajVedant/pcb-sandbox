"""E258 control arm: plain v40 flags, 360 s, seed 0 on the original input. usage: e258_ctl.py <tag> <board dir name>"""
import os, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
V40 = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
       "--dangling-clean", "--power-pour-after", "--retry-left"]
tag, name = sys.argv[1:3]
src = ROOT / "runs/eval/fr-keepout@v40-e14-c2/dev-v2-rs2" / name / "s0"
d = ROOT / "runs/builder/e258" / tag / "ctl"
d.mkdir(parents=True, exist_ok=True)
for f in ("input.kicad_pcb", "input.kicad_pro"):
    (d / f).write_bytes((src / f).read_bytes())
env = {k: v for k, v in os.environ.items() if k != "DISPLAY"}
r = subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout", str(d / "input.kicad_pcb"), str(d / "final.kicad_pcb"), "360", "0"] + V40,
                   capture_output=True, text=True, cwd=ROOT, env=env)
(d / "run.log").write_text(r.stdout[-3000:] + r.stderr[-3000:])
print(tag, "ctl", r.returncode)
