"""Print candidate_info and tier detail of one board from the v9-wip results (run from runs/wt/e1)."""
import json
import sys

for line in open("runs/eval/fr-keepout-v9-wip/smoke/results.jsonl"):
    r = json.loads(line)
    if r["board"] == sys.argv[1]:
        ci = r["candidate_info"]
        print(json.dumps({k: ci.get(k) for k in sys.argv[2:]})[:1500])
        print(json.dumps(r["tiers"]["detail"])[:900])
