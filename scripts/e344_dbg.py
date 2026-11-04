import sys, json
sys.argv = ["x", "--models"]
sys.path.insert(0, "scripts")
import e344_build as B
sp = json.load(open("runs/builder/e076/splits.json"))
for n in sp["val"][:6]:
    r = B.one(n)[1]
    print(n, {k: (v if k != "rows" else len(v)) for k, v in r.items()})
