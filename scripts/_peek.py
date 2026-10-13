import json,glob,collections
c=collections.Counter();ex={}
for f in glob.glob("runs/eval/joint-search-v2-place-v2-e7-r1/place-v2/*/routed_drc.json"):
    for it in json.load(open(f))["unconnected_items"]:
        for p in it["items"][:2]:
            k=p["description"].split(" [")[0].rsplit(" ",1)[0][:14]
            c[k]+=1; ex.setdefault(k,p["description"])
print(c.most_common(8)); print(list(ex.values())[:6])
