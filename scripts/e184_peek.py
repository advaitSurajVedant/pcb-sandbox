import json,glob,collections
c=collections.Counter(); 
for f in glob.glob("runs/builder/e167/rows/*.jsonl"):
    for l in open(f):
        r=json.loads(l); c[r["board"]]+=1
print(len(c)); print([b for b in c if "Aleste" in b or "PSLab" in b or "120-ch" in b])
print(sorted(c.items(), key=lambda x:-x[1])[:3]); print(list(r.keys()))
