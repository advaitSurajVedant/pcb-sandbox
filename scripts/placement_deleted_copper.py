"""Which items does routed_drc.json name on boards that lose connections to deleted copper (Referee draft run)?
usage: python3 scripts/placement_deleted_copper.py BOARD [BOARD ...]   (prints <= 20 lines per board)"""
import json
import sys
from collections import Counter

D = "runs/eval/placement-v2-place-v1-draft/place-v1/"
rows = {}
for ln in open(D + "rows.jsonl"):
    r = json.loads(ln)
    rows[r["board"]] = r
for b in sys.argv[1:]:
    det = rows[b]["tiers"]["detail"]
    print(b, "required", det["required"], "unconnected_legal", det["unconnected_legal"], "deleted", det["deleted_copper"],
          "errors", det["error_types"])
    d = json.load(open(D + b + "/routed_drc.json"))
    c = Counter()
    for v in d["violations"]:
        its = tuple(sorted(i.get("description", "")[:70] for i in v.get("items", [])))
        c[(v["type"], its)] += 1
    for k, n in c.most_common(8):
        print("  ", n, k[0], k[1])
