"""pcb-mh3e wave runner (informational). usage: grid_v23_wave.py <mode on|off> <tag> <reps> [suite/board ...|all] [--max N] [--time S]
Runs scripts/grid_v23_board.py per board, 4 at once; skips boards with a row runs/builder/grid-v23/rows/<suite>__<board>__<tag>.json.
Stops starting new waves after --time seconds (default 480). One line per wave."""
import json
import subprocess
import sys
import time
from pathlib import Path

R = Path(__file__).resolve().parents[1]
O = R / "runs/builder/grid-v23"
mode, tag, reps = sys.argv[1], sys.argv[2], sys.argv[3]
args = sys.argv[4:]
tmax = 480.0
mx = 10 ** 6
if "--time" in args:
    i = args.index("--time")
    tmax = float(args[i + 1])
    del args[i:i + 2]
if "--max" in args:
    i = args.index("--max")
    mx = int(args[i + 1])
    del args[i:i + 2]
boards = json.loads((O / "boards.json").read_text())
if args and args != ["all"]:
    boards = [b for b in boards if f"{b['suite']}/{b['board']}" in args]
todo = [b for b in boards if not (O / "rows" / f"{b['suite']}__{b['board']}__{tag}.json").exists()][:mx]
t0 = time.monotonic()
(O / "logs").mkdir(exist_ok=True)
W = 4
for i in range(0, len(todo), W):
    if time.monotonic() - t0 > tmax:
        print(f"time stop; left {len(todo) - i}")
        break
    wave = todo[i:i + W]
    ps = []
    for b in wave:
        lg = open(O / "logs" / f"{b['suite']}__{b['board']}__{tag}.log", "w")
        ps.append(subprocess.Popen(["/usr/bin/env", "uv", "run", "python", str(R / "scripts/grid_v23_board.py"), b["suite"],
                                    b["board"], b["dir"], reps, tag, mode], cwd=R, stdout=lg, stderr=subprocess.STDOUT))
    for p in ps:
        p.wait()
    res = []
    for b in wave:
        f = O / "rows" / f"{b['suite']}__{b['board']}__{tag}.json"
        if f.exists():
            r = json.loads(f.read_text())
            res.append(f"{b['board']}:{r['witness']}:" + ",".join(str(x.get("after")) for x in r.get("replays", [])))
        else:
            res.append(f"{b['board']}:NOROW")
    print(f"wave {i // W} {int(time.monotonic() - t0)}s " + " | ".join(res), flush=True)
else:
    print("done")
