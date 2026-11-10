import json, sys
sys.argv = sys.argv[:1]
sys.path.insert(0, "/home/advait/pcb-sandbox/scripts")
from e488_s1 import *
exec(open(R + "scripts/e488_rule.py").read().split("des = json.load")[0].split("from e488_s1 import *")[1])
t = json.load(open(R + "runs/builder/e488/s1_table.json"))
for n in ("KK1",):
    for r in t["designer"][n]["stretches"]:
        print("D", n, r)
d = json.load(open(R + "data/trunks-e484/" + KEY)); b = json.load(open(R + "data/trunks-e485-F/" + KEY))
for n in KK:
    ds = [(tuple(s["a"]), tuple(s["b"])) for s in d["segments"] if s["net"] == n]
    bs = [(tuple(s["a"]), tuple(s["b"])) for s in b["segments"] if s["net"] == n]
    print(n[-3:], "B within 3mm of designer", round(within(bs, ds, 3), 2), "designer within 3mm of B", round(within(ds, bs, 3), 2))
