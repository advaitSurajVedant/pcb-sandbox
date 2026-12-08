"""E599: run the place stage for board slice [lo:hi] of the record list. usage: e599_batch.py lo hi"""
import json
import subprocess
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
lo, hi = int(sys.argv[1]), int(sys.argv[2])
bs = [x["board"] for x in json.load(open(ROOT / "runs/e597loop/record_v_launcher.json"))][lo:hi]
r = subprocess.run(["uv", "run", "python", "router/e599_pipeline_launch.py", "place", "--boards", ",".join(bs)],
                   cwd=str(ROOT), capture_output=True, text=True, timeout=590)
print("\n".join((r.stdout + r.stderr).splitlines()[-4:]))
