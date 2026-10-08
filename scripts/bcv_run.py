"""Run the v9-wip spec on boards in the e1 worktree (cwd) and print one line per board.
Usage (from runs/wt/e1): python -m scripts.bcv_run <boards,comma> [KEY:VAL ...]   (KEY:VAL go to the environment)"""
import json
import os
import subprocess
import sys

SPEC = "/home/advait/pcb-sandbox/runs/builder/fr-keepout-v9-wip.json"
env = dict(os.environ)
for kv in sys.argv[2:]:
    k, v = kv.split(":", 1)
    env[k] = v
p = subprocess.run([sys.executable, "-m", "eval.run_suite", SPEC, "smoke", "--boards", sys.argv[1]],
                   env=env, capture_output=True, text=True)
if p.returncode:
    print(p.stderr[-800:])
for line in open("runs/eval/fr-keepout-v9-wip/smoke/results.jsonl"):
    r = json.loads(line)
    t, d = r["tiers"], r["tiers"].get("detail", {})
    x = (r.get("candidate_info") or {}).get("reroute") or {}
    rds = ",".join("%s/%s%s" % (q.get("fr_unrouted"), q.get("score"), "*" if q.get("accepted") else "")
                   for q in x.get("rounds", []))
    print("%-18s %4.0fs T0=%s T1=%s T2=%.3f unc=%s T3=%s %s->%s rounds=%s skip=%s" % (
        r["board"][:18], r["runtime_s"], t["T0_integrity_ok"], t["T1_shorts"], t["T2_legal_completion"],
        d.get("unconnected_legal"), t["T3_drc_errors"], x.get("before"), x.get("after"), rds, x.get("skipped")))
