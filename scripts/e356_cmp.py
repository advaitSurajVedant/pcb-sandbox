import json
sr={}
for l in open("runs/builder/e356/lay/rows.jsonl"):
    r=json.loads(l); sr[r["board"]]=r
for l in open("runs/builder/e356/sw/rows.jsonl"):
    r=json.loads(l)
    if r["arm"]!="SW1": continue
    s=sr.get(r["board"],{})
    print(r["board"][:28], "cov", s.get("coverage"), "->", r["coverage"], "secs", s.get("secs"), "->", r["secs"], "clr", r.get("clr_errs"))
