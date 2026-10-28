import collections
import json

r = json.load(open("runs/e190/strict_rows_Aleste_ExG_P8000.json"))
rej = {}
for b, i in r.items():
    c = collections.Counter()
    for x in i["rejects"]:
        for t, n in x["added"].items():
            c[t] += n
    rej[b] = dict(rejects=i["rejects"], types=dict(c))
json.dump(rej, open("runs/e190/rejects.json", "w"), indent=1)
print({b: v["types"] for b, v in rej.items()})
