"""Step 2 trial wave: for one board run n1, n2 (rule none) and o1, o2 (rule one) at the same time from the stored
state 0 (runs/builder/js-v3/state0/<board>), budget 300, seed 0. Foreground; waits for all four.
usage: python3 scripts/js_wave.py <board_dir_name> [run names, default n1 n2 o1 o2]"""
import json
import subprocess
import sys
from pathlib import Path

root = Path("runs/builder/js-v3")
b = sys.argv[1]
runs = sys.argv[2:] or ["n1", "n2", "o1", "o2"]
s0s = {r.split("\t")[0]: r.split("\t")[3] for r in (root / "state0.tsv").read_text().splitlines()[1:]}
procs = []
for r in runs:
    rule = "none" if r.startswith("n") else "one"
    out = root / "k2" / r / b
    out.mkdir(parents=True, exist_ok=True)
    f = open(root / "k2" / f"{r}.{b}.out", "w")
    procs.append((r, subprocess.Popen(
        [sys.executable, "scripts/js_run.py", b, str(out), "300", "1", str(root / "state0" / b / "out.kicad_pcb"),
         s0s[b], rule], stdout=f, stderr=subprocess.STDOUT)))
for r, p in procs:
    p.wait()
    last = (root / "k2" / f"{r}.{b}.out").read_text().strip().splitlines()[-1:]
    print(r, p.returncode, (last[0][:230] if last else ""))
