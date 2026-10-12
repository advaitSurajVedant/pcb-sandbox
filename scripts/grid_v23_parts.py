"""pcb-mh3e: single-part replays (ARC, HOLE, MASK) through the screened copy for the WORSE boards. 2 reps each, 4 at once.
Rows: runs/builder/grid-x/rows/<suite>__<board>__<PART>.json (grid_x_board.py). Prints one line per board/part."""
import json
import os
import subprocess
import sys
from pathlib import Path

R = Path(__file__).resolve().parents[1]
boards = json.loads((R / "runs/builder/grid-v23/boards.json").read_text())
want = sys.argv[1:]
jobs = []
for b in boards:
    if f"{b['suite']}/{b['board']}" in want:
        for part in ("ARC", "HOLE", "MASK"):
            jobs.append((b, part))
for i in range(0, len(jobs), 4):
    ps = []
    for b, part in jobs[i:i + 4]:
        env = dict(os.environ, GRIDX=part)
        ps.append((b, part, subprocess.Popen(["uv", "run", "python", str(R / "scripts/grid_x_board.py"), b["suite"], b["board"],
                                              b["dir"], "2", part, part], cwd=R, env=env, stdout=subprocess.DEVNULL,
                                             stderr=subprocess.DEVNULL)))
    for b, part, p in ps:
        p.wait()
        f = R / "runs/builder/grid-x/rows" / f"{b['suite']}__{b['board']}__{part}.json"
        if f.exists():
            r = json.loads(f.read_text())
            print(b["board"][:40], part, r["witness"], [x.get("after") for x in r.get("replays", [])], flush=True)
        else:
            print(b["board"][:40], part, "NOROW", flush=True)
