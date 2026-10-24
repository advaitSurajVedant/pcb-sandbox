import json,glob
r=[x for f in sorted(glob.glob("runs/builder/e072/finish_shard*of3.json")) for x in json.load(open(f))]
json.dump(r,open("runs/builder/e072/finish_r1.json","w"),indent=1)
imp=sum(1 for x in r if x.get("after") and x["after"]["left"] is not None and x["before"]["left"] is not None and x["after"]["left"]<x["before"]["left"])
print(len(r),"improved opens:",imp,"clean after:",sum(1 for x in r if x.get("after",{}).get("clean")),"median s",sorted(x.get("s",0) for x in r)[len(r)//2])
