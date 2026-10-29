"""E217: rerun the core trunk-only with bundle FAILED laid first. usage: e217_swap.py k|p failed blocker -> one json line."""
import json
import os
import subprocess
import sys

w, f, b = sys.argv[1], sys.argv[2], sys.argv[3]
tag = "e217%s_s%s_%s" % (w, f, b)
env = dict(os.environ, E217_FIRST=f)
subprocess.run(["sh", "scripts/e214_run.sh", w, tag, "--inner", "1", "--tl", "0"], env=env, capture_output=True)
r = json.load(open("runs/builder/e214/%s.json" % tag))
L = {x["idx"]: x["laid"] for x in r["bundles"]}
print(json.dumps(dict(board=w, failed=int(f), blocker=int(b), failed_laid=L[int(f)], blocker_laid=L[int(b)], total=r["summary"]["wires_laid"])))
