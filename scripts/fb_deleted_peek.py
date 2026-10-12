"""pcb-koml helper: print where the stored record of one board is and its fallback fields. usage: peek.py <dir>"""
import json
import os
import sys

d = sys.argv[1]
print(sorted(os.listdir(d))[:14])
for f in ("candidate.log", "router.log"):
    p = os.path.join(d, f)
    if os.path.exists(p):
        rows = [json.loads(x) for x in open(p, errors="replace") if x.startswith("{")]
        l = rows[-1]
        fb = l.get("fallback") or {}
        print(f, {k: v for k, v in fb.items() if k != "batches"})
        print([(b["n"], b["accepted"], b["score"], b["s"]) for b in fb.get("batches", [])], l.get("budget_s"))
