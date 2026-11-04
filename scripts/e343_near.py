import json,collections
t=collections.defaultdict(collections.Counter)
for l in open("runs/builder/e343/rows.jsonl"):
    r=json.loads(l); e=r.get("e340")
    if e and r["arm"] in("S0","S"):
        for k in("pad","pad_near","pad_shallow","pad_both"): t[r["arm"]][k]+=e.get(k,0)
print({a:dict(v) for a,v in t.items()})
