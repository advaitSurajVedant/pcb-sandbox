import json, glob
n = 0
for f in sorted(glob.glob("runs/builder/e434/b/res*.json")):
    d = json.load(open(f))
    for r in d["rows"]:
        g = r.get("grid_res") or {}
        fi = r.get("fine") or {}
        n += 1
        print(f.split("/")[-1], r["net"], r.get("attempted"), r.get("why", ""), "| base:", r.get("reason"), g.get("expanded"), g.get("grid"),
              "| fine:", fi.get("reason"), fi.get("expanded"), fi.get("grid"), "| laid", r.get("laid_kept"), r.get("added"))
print(n)
