"""E167 dry: the 3 boards side by side (3 processes). usage: tools/gpu-run e167dry uv run python scripts/e167_dry.py"""
import subprocess
from pathlib import Path
root = Path(__file__).resolve().parents[1]
bs = ["1Bitsy_1bitsy", "Apple-M0110-BT_Apple_M0110", "BMS-bq76940_EvaluationsBoard"]
(root / "runs/builder/e167").mkdir(parents=True, exist_ok=True)
ps = [subprocess.Popen(["uv", "run", "python", "scripts/e167_data.py", "run", b], cwd=root,
                       stdout=open(root / f"runs/builder/e167/dry_{b}.out", "w"), stderr=subprocess.STDOUT) for b in bs]
print([p.wait() for p in ps])
