"""E450 gate table from runs/builder/e450/<tag>/rows.jsonl. Usage: e450_gate.py c2"""
import json
import sys
import collections

tag = sys.argv[1] if len(sys.argv) > 1 else "c2"
rows = [json.loads(l) for l in open(f"runs/builder/e450/{tag}/rows.jsonl") if l.strip()]
by = collections.defaultdict(dict)
for r in rows:
    by[r["board"]][r["arm"]] = r
ok_all = len(by) >= 2
for b, a in by.items():
    bf, pl = a.get("bf"), a.get("plain")
    if (not bf or not pl or bf.get("status") != "ok" or pl.get("status") != "ok"
            or bf.get("opens") is None or pl.get("opens") is None):
        print(b[:24], "PENDING/ERR", {k: v.get("status") for k, v in a.items()})
        ok_all = False
        continue
    g_open = bf["opens"] <= pl["opens"]
    stop = bf["opens"] > pl["opens"] + 5
    g_drc = bf.get("mask_bridge", 0) <= pl.get("mask_bridge", 0) and bf.get("drc_shorts", 0) == 0
    verdict = "PASS" if g_open and g_drc else ("STOP" if stop or not g_drc else "MISS")
    print(b[:24], "opens bf/plain", bf["opens"], pl["opens"], "vias", bf.get("vias"), pl.get("vias"),
          "mb", bf.get("mask_bridge"), pl.get("mask_bridge"), "shorts", bf.get("drc_shorts"), verdict)
    ok_all = ok_all and g_open and g_drc
print("karabas via-free: run scripts/e450_count37.py separately")
print("ALL_PASS" if ok_all else "NOT_ALL_PASS")
