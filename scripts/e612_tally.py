import collections
import glob
import json

ROOT = "/home/advait/pcb-sandbox/runs/e612/"
tot = collections.Counter()
bins = [(0, 10), (10, 30), (30, 60), (60, 1e9)]
bt = {b: [0, 0] for b in bins}
for f in sorted(glob.glob(ROOT + "cause_*.json")):
    r = json.load(open(f))
    fl = [x for x in r if not x["found"]]
    c = collections.Counter()
    for x in fl:
        cl = x["classes"]
        c[max(cl, key=cl.get) if cl else "nocollide"] += 1
        tot["fail"] += 1
        tot["collide" if x["collide"] else "nocollide"] += 1
        tot["bigcap"] += bool(x["found_bigcap"])
        tot["entry_empty"] += bool(x["entry_empty"])
    for x in r:
        for b in bins:
            if b[0] <= x["len"] < b[1]:
                bt[b][0] += 1
                bt[b][1] += x["found"]
    print(f.split("cause_")[1][:12], len(r), "fail", len(fl), dict(c), "g", {x["grid_g"] for x in fl})
print(dict(tot))
print({str(b): v for b, v in bt.items()})
