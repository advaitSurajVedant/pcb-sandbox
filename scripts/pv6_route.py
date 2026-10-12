"""placement-v6 item 3 (informational): routes of v6's placed board through the end-to-end scorer (eval.e2e).
usage: python scripts/pv6_route.py BOARD [BOARD ...]   -> two routes per board (r1, r2), 4 at a time, CPUs 8-15,24-31
Writes runs/builder/placement-v6/route/<board>-<r>/row.json; prints one JSON line per row."""
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

R = Path(__file__).resolve().parent.parent
OUT = R / "runs/builder/placement-v6/route"
SRC = R / "runs/eval/placement-v4-place-v2-e7-r2/place-v2"
CPUS = set(range(8, 16)) | set(range(24, 32))


def one(job):
    b, k = job
    d = OUT / f"{b}-r{k}"
    rj = d / "row.json"
    if rj.exists():
        return job, json.loads(rj.read_text())
    d.mkdir(parents=True, exist_ok=True)
    pl = SRC / b / "place"
    t0 = time.time()
    try:
        p = subprocess.run(["uv", "run", "python", "-m", "eval.e2e", str(pl / "input.kicad_pcb"), str(pl / "fixed.json"),
                            str(R / "runs/builder/placement-v6/v2" / b / "placed.kicad_pcb"), str(d / "wd")],
                           cwd=R, capture_output=True, text=True, timeout=560,
                           preexec_fn=lambda: os.sched_setaffinity(0, CPUS))
        try:
            row = json.loads(p.stdout.strip().splitlines()[-1])
        except Exception:
            row = {"error": (p.stderr or p.stdout)[-300:]}
    except subprocess.TimeoutExpired:
        row = {"error": "timeout"}
    row["wall_s"] = round(time.time() - t0, 1)
    rj.write_text(json.dumps(row))
    return job, row


jobs = [(b, k) for b in sys.argv[1:] for k in (1, 2)]
with ThreadPoolExecutor(4) as ex:
    for job, row in ex.map(one, jobs):
        keep = {k: row.get(k) for k in ("P0_ok", "router", "T0", "T1", "T2", "clean", "open", "unrouted", "error", "wall_s")
                if k in row}
        print(json.dumps({"board": job[0][:24], "run": job[1], **keep}))
