"""One job for E312 + E311: karabas with kept lanes (1 worker) beside router/e311_launch.py (--jobs 7); if fewer than 8
of 38 lane nets are kept (runs/builder/e312/lanes_kept.json) run E311 alone with --jobs 8. --dry prints the commands."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
kept = json.loads((ROOT / "runs/builder/e312/lanes_kept.json").read_text())["kept_n"]
cmds = []
if kept >= 8:
    cmds.append(["uv", "run", "python", "router/e312_launch.py"])
cmds.append(["uv", "run", "python", "router/e311_launch.py", "--jobs", "7" if kept >= 8 else "8"])
if "--dry" in sys.argv:
    print("kept", kept)
    for c in cmds:
        print(" ".join(c))
    sys.exit(0)
ps = [subprocess.Popen(c, cwd=ROOT) for c in cmds]
sys.exit(max(p.wait() for p in ps))
