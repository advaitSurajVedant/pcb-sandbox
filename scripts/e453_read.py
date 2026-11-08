"""E453 read: python scripts/e453_read.py [rows.jsonl]. Gate: e453 opens<=plain, mask_bridge not worse, shorts 0; bundle score printed."""
import json
import sys
import collections

p = sys.argv[1] if len(sys.argv) > 1 else "runs/builder/e453/c1/rows.jsonl"
by = collections.defaultdict(dict)
for l in open(p):
    if l.strip():
        r = json.loads(l)
        by[r["board"]][r["arm"]] = r
ok = True
for b, a in by.items():
    e = a.get("e453") or a.get("bf")
    pl = a.get("plain")
    if not e or not pl or e.get("opens") is None or pl.get("opens") is None:
        print(b[:24], "PENDING/ERR", {k: v.get("status") for k, v in a.items()})
        ok = False
        continue
    g = (e["opens"] <= pl["opens"] and e.get("mask_bridge", 0) <= pl.get("mask_bridge", 0)
         and e.get("drc_shorts", 0) == 0)
    print(b[:24], "opens", e["opens"], pl["opens"], "vias", e.get("vias"), pl.get("vias"),
          "mb", e.get("mask_bridge"), pl.get("mask_bridge"), "shorts", e.get("drc_shorts"),
          "PASS" if g else "FAIL")
    print("  bundle e453:", (e.get("bundle_score") or "")[-160:].replace("\n", " "))
    print("  bundle plain:", (pl.get("bundle_score") or "")[-160:].replace("\n", " "))
    ok = ok and g
print("GATE_OK (check bundle mm up by eye)" if ok else "GATE_NOT_OK")
