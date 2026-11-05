import json
import os
from collections import Counter

R = "runs/autopsy/%s/dev-v2-rs2/%s.json"
BOARDS = {"Aleste": ("pcbench__Aleste-520EX_aleste", "data/trunks/1efb10c525127ea8.json"),
          "karabas": ("pcbench__karabas-nano_karabas-nano-revB", "data/trunks/c82febb9497cd46e.json")}
RUNS = ["fr-keepout@v61-e14-c1", "fr-keepout@v61-e14-c2", "fr-keepout@v61-e14-c3",
        "fr-keepout@v57-e14-c1", "fr-keepout@v57-e14-c2", "fr-keepout@v57-e14-c3"]
out = {}
for bn, (b, plan) in BOARDS.items():
    tn = {s["net"] for s in json.load(open(plan))["segments"]}
    for r in RUNS:
        f = R % (r, b)
        if not os.path.exists(f):
            out[bn + " " + r] = "no autopsy (crash or clean)"
            continue
        d = json.load(open(f))
        c = Counter()
        for o in d["list"]:
            bl = o.get("blockers") or []
            c[o["class"]] += 1
            if o["class"] in ("wires", "via"):
                c[o["class"] + ("_trunk_blocked" if any(x in tn for x in bl) else "_other")] += 1
        out[bn + " " + r] = {"opens": d["opens"], "classes": dict(c), "trunk_nets": len(tn)}
json.dump(out, open("runs/builder/e379/opens.json", "w"), indent=1)
for k, v in out.items():
    print(k, json.dumps(v))
