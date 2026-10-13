import json,glob
c=json.load(open("runs/board-levels/check.json"))
rows=c if isinstance(c,list) else c.get("checks", c)
v=[r for r in rows if isinstance(r,dict) and ("v23" in r["version"] or "joint-search-v2 (3 runs" in r["version"])]
print(len(v), sum(1 for r in v if not r["match"]))
for r in v:
    if r["group"]=="all" and r["what"]!="n": print(r["suite"],r["version"][:20],r["run"],r["what"],r["page"],r["stated"])
miss=0
for p in ["runs/eval/fr-keepout@v23-e7/dev-v2","runs/eval/fr-keepout@v23-e7-rr/dev-v2","runs/eval/fr-keepout@v23-e7/dev"]:
    for b in json.load(open(p+"/summary.json"))["rows"]:
        t=b.get("tiers") or {}
        for k in ("T2_legal_completion","clean_pass","T0_integrity_ok"):
            if k not in t or t[k] is None: miss+=1
for ln in open("runs/eval/joint-search-v2-place-v2-e7-r3/place-v2/rows.jsonl"):
    if ln.strip():
        b=json.loads(ln); t=b.get("tiers") or {}
        for k in ("T2_legal_completion","clean_pass","T0_integrity_ok"):
            if k not in t or t[k] is None: miss+=1
        if "P0_ok" not in b: miss+=1
print("missing",miss)
