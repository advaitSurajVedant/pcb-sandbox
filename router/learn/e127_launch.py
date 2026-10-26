"""Run the E127 s1 arms (first, best) on 3 boards in parallel; usage: e127_launch.py <budget_s>."""
import json
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
budget = sys.argv[1]
t0 = time.time()
procs = []
os.makedirs(ROOT + "/runs/builder/e127/first", exist_ok=True)
os.makedirs(ROOT + "/runs/builder/e127/best", exist_ok=True)
for arm in ("first", "best"):
    for b in ("PSLab", "karabas-nano", "P8000"):
        log = open("%s/runs/builder/e127_%s_%s.log" % (ROOT, arm, b), "w")
        procs.append((arm, b, subprocess.Popen(
            ["/usr/bin/python3", ROOT + "/scripts/e127_finish.py", b, budget, arm],
            cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)))
codes = {"%s/%s" % (a, b): p.wait() for a, b, p in procs}
have = {"%s/%s" % (a, b): os.path.exists("%s/runs/builder/e127/%s/%s.json" % (ROOT, a, b))
        for a, b, _ in procs}
print(json.dumps({"codes": codes, "json": have, "secs": round(time.time() - t0)}))
