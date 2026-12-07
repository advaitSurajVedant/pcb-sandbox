"""E591: re-pick routed layouts in runs/e591/plan.json: 3 V + 3 H per sep (4, 8) by lowest HPWL, one per equal-HPWL twin pair."""
import json
f = "runs/e591/plan.json"
p = json.load(open(f))
picked = []
for sep in (4.0, 8.0):
    for ax in ("V", "H"):
        seen = set()
        c = [x for x in p["layouts"][1:] if x["params"]["sep"] == sep and x["params"]["axis"] == ax]
        c.sort(key=lambda x: (x["hpwl"], x["arm"]))
        n = 0
        for x in c:
            k = round(x["hpwl"], 1)
            if k in seen:
                continue
            seen.add(k)
            picked.append(x["arm"])
            n += 1
            if n == 3:
                break
for x in p["layouts"][1:]:
    x["route"] = x["arm"] in picked
p["layouts"][0]["route"] = True
json.dump(p, open(f, "w"), indent=1)
print(len(picked), picked)
