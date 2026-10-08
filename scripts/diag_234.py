"""pcb-234 diagnosis helper: print router info and evaluator tier detail for boards in a results.jsonl."""
import json
import sys

path, boards = sys.argv[1], sys.argv[2:]
KEEP = ("minima", "freerouting_cap_s", "job_timeout_s", "freerouting_exit", "fr_final", "ses_widened", "legalize")
for line in open(path):
    r = json.loads(line)
    if r["board"] in boards:
        ci = r.get("candidate_info", {})
        print(r["board"], r["status"], r["runtime_s"], dict((k, ci.get(k)) for k in KEEP))
        rest = dict((k, v) for k, v in r.items() if k != "candidate_info")
        print("  ", json.dumps(rest)[:1200])
