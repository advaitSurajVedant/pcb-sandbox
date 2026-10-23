"""Print fallback/dangling timings of the 3 reruns (<=6 lines)."""
import json
for s in (1, 2, 3):
    ls = open("runs/builder/fr-keepout-v43/rerun/v38-h%d/run.log" % s).read().splitlines()
    d = json.loads(ls[2])
    f = d.get("fallback", {})
    g = d.get("dangling", {})
    print(s, "total", d.get("total_s"), "fb", {k: f.get(k) for k in ("tried", "rounds", "after", "start_s", "end_left_s", "reserve_s")},
          "dang", g.get("rounds"), g.get("deleted"), g.get("s"), g.get("by_deadline"))
print(sorted(f)[:30])
for s in (1, 2, 3):
    d = json.loads(open("runs/builder/fr-keepout-v43/rerun/v38-h%d/run.log" % s).read().splitlines()[2])
    f = d["fallback"]
    b = sum(x.get("s", 0) for x in f.get("batches", []))
    print(s, "drc0", f.get("drc0_s"), "batches", round(b, 1), "cleanup", str(f.get("cleanup"))[:90], "dang_s", d["dangling"]["s"])
