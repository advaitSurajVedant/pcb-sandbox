import json,os
o=json.load(open(os.environ["TMPDIR"]+"/bl_old/table.json")); n=json.load(open("runs/board-levels/table.json"))
def flat(x,p=""):
    if isinstance(x,dict):
        for k,v in x.items(): yield from flat(v,p+"/"+str(k))
    elif isinstance(x,list):
        for i,v in enumerate(x): yield from flat(v,p+"/"+str(i))
    else: yield p,x
a=dict(flat(o)); b=dict(flat(n))
ch=sorted({k for k in set(a)|set(b) if a.get(k)!=b.get(k)})
import collections
c=collections.Counter("/".join(k.split("/")[1:5]) for k in ch)
for k,v in list(c.items())[:15]: print(v,k)
c2=json.load(open("runs/board-levels/check.json")); r=c2 if isinstance(c2,list) else c2.get("checks",c2)
print(sum(1 for x in r if x.get("match") is False), len(r))
