"""Run e414_pairs.py for squares 0..2 in parallel (python3 so pcbnew imports)."""
import subprocess
from pathlib import Path
R = Path(__file__).resolve().parents[1]
ps = []
for i in range(3):
    ps.append(subprocess.Popen(["/usr/bin/python3", str(R / "scripts/e414_pairs.py"), str(i)],
                               stdout=open(R / ("runs/builder/e414/s2_w%d.log" % i), "w"), stderr=subprocess.STDOUT, cwd=R))
for p in ps:
    p.wait()
