import json,glob,collections
tot=collections.Counter();n=0;rows=[]
for f in sorted(glob.glob("runs/builder/e265/pcbench__*.json")):
    d=json.load(open(f))
    for r in d.get("rej",[]):
        n+=1;tot.update(r["types"]);rows.append((d["board"][-18:],r["net"],r["cls"],r["vias"],tuple(sorted(r["types"]))))
print(n,dict(tot))
import collections as c
print(c.Counter(tuple(r[4]) for r in rows).most_common(8))
print(c.Counter(r[2] for r in rows))
