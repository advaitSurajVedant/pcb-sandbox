import json, glob, os, time
R = "runs/e143"
start = time.mktime(time.strptime("2026-10-27 00:12", "%Y-%m-%d %H:%M"))
out = {}
for arm in ("e161", "v40x2"):
    for d in sorted(glob.glob(R + "/" + arm + "/pcbench__*")):
        b = os.path.basename(d)[9:]
        e = d + "/err.log"
        l = d + "/log.json"
        t = open(e).read() if os.path.exists(e) else ""
        ln = [x for x in t.splitlines() if x.startswith("e161:")]
        lj = {}
        if os.path.exists(l) and os.path.getsize(l):
            lines = [x for x in open(l).read().splitlines() if x.strip()]
            try:
                lj = json.loads(lines[-1])
            except Exception:
                lj = {}
        ok = os.path.exists(e) and os.path.getmtime(e) > start
        out.setdefault(b, {})[arm] = {"fresh": ok, "log": bool(lj), "budget": lj.get("budget_s"),
                                      "e161": ln[-2:], "keys": [k for k in lj if k in ("final", "total_s", "time_s")]}
json.dump(out, open("runs/builder/e161/read.json", "w"), indent=1)
for b, v in out.items():
    for a, x in v.items():
        print(b[:20], a, x["fresh"], x["log"], x["budget"], x["e161"])
