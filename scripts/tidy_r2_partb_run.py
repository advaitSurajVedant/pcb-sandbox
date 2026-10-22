"""pcb-48oi part B (informational): v37 command + via pass (+ direction/bend prices) on 2 boards.
usage: tidy_r2_partb_run.py BUDGET   -> runs/builder/tidy-small-r2/partB/{via,dir}/<board>; 4 runs at once."""
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

budget = sys.argv[1]
out = Path("runs/builder/tidy-small-r2/partB")
S = Path("runs/eval/fr-keepout@v37-e10-r1/dev-v2-rs2")
BASE = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
        "--dangling-clean", "--via-price-second", "1000"]
DIR = ["--dir-prices-second", "undesired_direction_trace_cost=10,default_bend_cost=20"]
jobs = [(v, b) for b in ("cobwebb-junction-box_CobwebbJunctionBox", "mini-whip_mini-whip") for v in ("dir",)]


def go(j):
    v, b = j
    d = out / v / b
    if (d / "routed.kicad_pcb").is_file():
        return j
    d.mkdir(parents=True, exist_ok=True)
    for f in ("input.kicad_pcb", "input.kicad_pro", "input.kicad_dru"):
        shutil.copy(S / f"pcbench__{b}" / "s0" / f, d / f)
    with open(d / "run.log", "w") as lg:
        subprocess.run(["taskset", "-c", "0-7,16-23", "uv", "run", "python", "-m", "router.fr_keepout",
                        str(d / "input.kicad_pcb"), str(d / "routed.kicad_pcb"), budget, "0", *BASE,
                        *(DIR if v == "dir" else [])], stdout=lg, stderr=subprocess.STDOUT)
    return j


with ThreadPoolExecutor(4) as ex:
    for j in ex.map(go, jobs):
        print("done", j, flush=True)
