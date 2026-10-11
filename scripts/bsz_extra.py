"""pcb-bsz post-rule diagnostic (informational): ic-margin 2 and 3 on motor and the two boards that fell below 1 under 4.
usage: bsz_extra.py place | route   (route: 4 at a time, foreground)
Folders runs/builder/placement-v5-motor/extra/BOARD/m{2,3}; rows in extra/BOARD/routes.jsonl."""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOARDS = ["motor-3xdrv8833-hw_ver1", "PWRmeter_PWMeter", "two-daisy-chained-shift-registers_two-shift-registers"]
JOBS = [(b, m) for b in BOARDS for m in (2, 3)]


def env(b):
    return dict(os.environ, BSZ_BOARD=b, BSZ_OUT=f"runs/builder/placement-v5-motor/extra/{b}")


def run(job):
    b, m = job
    if sys.argv[1] == "place":
        cmd = ["place", f"m{m}", "--channel", "1", "--spread", "2", "--ic-margin", str(m)]
    else:
        cmd = ["route", f"m{m}:r1"]
    p = subprocess.run(["uv", "run", "python", "scripts/bsz_trials.py"] + cmd, capture_output=True, text=True,
                       cwd=ROOT, env=env(b))
    out = [x for x in p.stdout.splitlines() if x.strip()]
    return b[:12], m, (out[-1][:230] if out else p.stderr[-150:])


with ThreadPoolExecutor(4) as ex:
    for r in ex.map(run, JOBS):
        print(*r)
