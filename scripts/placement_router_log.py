"""Print the router.log JSON lines of a Referee draft-run board, long values cut (<= 12 lines each).
usage: python3 scripts/placement_router_log.py BOARD [RUN=runs/eval/placement-v2-place-v1-draft/place-v1]"""
import json
import sys

b = sys.argv[1]
run = sys.argv[2] if len(sys.argv) > 2 else "runs/eval/placement-v2-place-v1-draft/place-v1"
for ln in open(run + "/" + b + "/router.log"):
    if not ln.startswith("{"):
        continue
    d = json.loads(ln)
    n = 0
    for k, v in d.items():
        if k == "minima":
            continue
        s = str(v)
        print("  ", k, "=", s if len(s) < 110 else s[:110] + "...")
        n += 1
        if n >= 40:
            break
