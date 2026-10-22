"""pcb-cjgt (informational): v37 command + --via-price-second N.
usage: tidy_r1_run.py OUTDIR N BUDGET board [board...]; 8 at a time."""
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

out, n, budget = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
boards = sys.argv[4:]
S = Path("runs/eval/fr-keepout@v37-e10-r1/dev-v2-rs2")
CMD = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
       "--dangling-clean", "--via-price-second", n, "--opt-threshold-second", "0"]


def go(b):
    d = out / b
    if (d / "routed.kicad_pcb").is_file():
        return b
    d.mkdir(parents=True, exist_ok=True)
    for f in ("input.kicad_pcb", "input.kicad_pro", "input.kicad_dru"):
        shutil.copy(S / f"pcbench__{b}" / "s0" / f, d / f)
    with open(d / "run.log", "w") as lg:
        subprocess.run(["taskset", "-c", "0-7,16-23", "uv", "run", "python", "-m", "router.fr_keepout",
                        str(d / "input.kicad_pcb"), str(d / "routed.kicad_pcb"), budget, "0", *CMD],
                       stdout=lg, stderr=subprocess.STDOUT)
    return b


with ThreadPoolExecutor(8) as ex:
    for b in ex.map(go, boards):
        print("done", b, flush=True)
