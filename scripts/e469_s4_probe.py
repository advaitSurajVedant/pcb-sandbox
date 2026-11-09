import json,math,collections
j=json.load(open("runs/builder/e469/s3.json"))
lay=json.load(open("data/trunks-e465/karabas.json"))["segments"]
print(len(lay), lay[0])
by=collections.defaultdict(list)
for s in lay: by[s["net"]].append(s)
for n in list(by)[:3]:
    print(n,[(s["layer"],[round(x,2) for x in s["a"]],[round(x,2) for x in s["b"]]) for s in by[n]])
print(len(by), j["total"], j["ribbon_mm"], j["orig_mm"])
