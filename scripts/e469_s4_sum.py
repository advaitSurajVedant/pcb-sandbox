import json,collections
j=json.load(open("runs/builder/e469/s4.json"))
c=collections.Counter(); ft=collections.Counter(); thf=collections.Counter()
for r in j["table"]:
    for k in filter(None,r[-1].split(",")): c[k]+=1
    if r[10]=="Y": ft[r[3]]+=1
# fan-only clashes: any clash among non-first-piece not tracked; report
print(dict(c), dict(ft))
print([ (r[0],r[1],r[12],r[13]) for r in j["table"]][:40])
