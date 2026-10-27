import json
from collections import defaultdict
rows = [json.loads(x) for x in open("runs/builder/e158/spread.jsonl")]
by = defaultdict(list)
for r in rows:
    by[r["board"]].append(r)
out = {}
for b, rs in by.items():
    ok = [r for r in rs if r.get("left") is not None and "error" not in r]
    # legal laid: laid minus DRC errors (conservative: each error costs at most one connection)
    for r in ok:
        r["laid"] = r["connections"] - r["left"]
        r["legal"] = r["laid"] - r.get("drc_errors", 0)
    s0 = next(r for r in ok if r["seed"] == 0)
    best = max(ok, key=lambda r: r["legal"])
    worst = min(ok, key=lambda r: r["legal"])
    bl = min(ok, key=lambda r: r["left"])
    out[b] = dict(n=len(ok), conns=s0["connections"], seed0_left=s0["left"], seed0_legal=s0["legal"],
                  best_legal=best["legal"], best_seed=best["seed"], worst_legal=worst["legal"],
                  mean_legal=round(sum(r["legal"] for r in ok) / len(ok), 1), best_left=bl["left"],
                  gain_legal=best["legal"] - s0["legal"], gain_left=s0["left"] - bl["left"])
    out[b]["go"] = out[b]["gain_legal"] >= 5 or out[b]["gain_left"] >= 0.1 * s0["left"]
    print(b[:12], out[b])
json.dump(out, open("runs/builder/e158/s1.json", "w"), indent=1)
print("boards GO:", sum(v["go"] for v in out.values()))
