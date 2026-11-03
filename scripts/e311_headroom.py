import json, statistics
from collections import defaultdict
L = json.load(open("runs/builder/e311/layouts.json"))
import glob
rs = [json.load(open(f)) for f in glob.glob('runs/builder/e311/full/layouts/*/*/row.json')]
print('rows', len(rs))
g = defaultdict(list)
for r in rs:
    if r.get("status") == "ok":
        g[r["board"]].append(r)
out = {}
npass = nfail = 0
for b, info in L.items():
    planned = len(info["layouts"])
    key = next((k for k in g if k.startswith(b[:12]) or b.startswith(k[:12])), None)
    v = g.get(key, [])
    o = [r["unconnected_legal"] for r in v]
    pick = [r["unconnected_legal"] for r in v if r.get("v9_pick")]
    wl = [r["unconnected_legal"] for r in v if r.get("wl_pick")]
    d = {"routed": len(v), "planned": planned}
    if o:
        d.update(min=min(o), med=statistics.median(o), max=max(o),
                 v9=pick[0] if pick else None, wl=wl[0] if wl else None)
        if pick:
            d["gap"] = pick[0] - min(o)
    d["status"] = "pass" if d.get("gap", 0) >= 5 else ("fail" if len(v) == planned else "open")
    npass += d["status"] == "pass"
    nfail += d["status"] == "fail"
    out[b] = d
    print(b[:20], d)
out["_stop"] = {"pass": npass, "fail": nfail}
json.dump(out, open("runs/builder/e311/headroom.json", "w"), indent=1)
print(out["_stop"])
