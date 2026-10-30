"""E225: the two long arm-F runs, in parallel. Launch: tools/gpu-run e225f uv run python scripts/e225_long.py"""
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ps = []
for b in ("srambo_1_srambo_1", "74Logic_SA_ADC_SA-ADC"):
    lo = open(ROOT / f"runs/builder/e225/F_{b}.log", "w")
    ps.append(subprocess.Popen(["uv", "run", "python", "scripts/e225_job.py", b, "F"], cwd=ROOT, stdout=lo,
                               stderr=subprocess.STDOUT))
for p in ps:
    p.wait()
print("done")
