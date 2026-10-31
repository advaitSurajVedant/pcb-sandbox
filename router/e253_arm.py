"""E253: route one arm dir (input.kicad_pcb) with Router v40, budget 2138 s (P8000's e14-c2 budget), seed 0.
usage: uv run python scripts/e253_arm.py <armdir>"""
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
V40 = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
       "--dangling-clean", "--power-pour-after", "--retry-left"]
d = Path(sys.argv[1])
t0 = time.time()
env = {k: v for k, v in os.environ.items() if k != "DISPLAY"}
env["PCB_STAGES"] = "1"
r = subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout", str(d / "input.kicad_pcb"),
                    str(d / "out.kicad_pcb"), "2138", "0"] + V40, capture_output=True, text=True, cwd=ROOT, env=env)
(d / "run.log").write_text(r.stdout[-3000:] + "\n" + r.stderr[-3000:])
print("done", r.returncode, round(time.time() - t0))
