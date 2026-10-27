"""E167 dry, foreground: 3 boards, pool of 3, cap 420 s."""
import json, subprocess, sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]
bs = ["1Bitsy_1bitsy", "Apple-M0110-BT_Apple_M0110", "BMS-bq76940_EvaluationsBoard"]
out = root / "runs/builder/e167"
ps = [subprocess.Popen(["uv", "run", "python", "scripts/e167_data.py", "run", b, "420"], cwd=root,
      stdout=open(out / f"dry_{b}.out", "w"), stderr=subprocess.STDOUT) for b in bs]
print([p.wait() for p in ps])
