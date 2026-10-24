"""usage: e061_e2e_on.py <step dir> <board without pcbench__ prefix>...  (switch ON, sequential)"""
import subprocess
import sys

step = sys.argv[1]
root = "/home/advait/pcb-sandbox"
import os
os.makedirs(f"{root}/runs/builder/bundle-core/{step}", exist_ok=True)
rows = f"{root}/runs/builder/bundle-core/{step}/e2e_rows.txt"
for b in sys.argv[2:]:
    with open(rows, "a") as f:
        subprocess.run(["taskset", "-c", "0-7,16-23", "python3", "scripts/bundle_core_e2e.py",
                        "pcbench__" + b, "300", step, "--open-space-cost"],
                       cwd=root, stdout=f, stderr=subprocess.STDOUT)
with open(rows, "a") as f:
    f.write("DONE\n")
