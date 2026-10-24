"""usage: e059_batch.py <step dir> <board without pcbench__>...: runs bundle_core_e2e.py per board (budget 600), rows to
runs/builder/bundle-core/<step>/e2e_rows.txt"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
step = sys.argv[1]
d = ROOT / "runs/builder/bundle-core" / step
d.mkdir(parents=True, exist_ok=True)
with open(d / "e2e_rows.txt", "a") as f:
    for b in sys.argv[2:]:
        subprocess.run(["taskset", "-c", "0-7,16-23", "python3", str(ROOT / "scripts/bundle_core_e2e.py"),
                        "pcbench__" + b, "600", step], stdout=f, stderr=subprocess.STDOUT, cwd=ROOT)
    f.write("DONE\n")
