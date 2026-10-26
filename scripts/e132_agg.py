import json
O = '/home/advait/pcb-sandbox/runs/builder/e132/'
out = {"boards": {}, "total": {}}
tot = {}
for b in ("PSLab", "karabas-nano", "P8000"):
    d = json.load(open(O + b + ".json"))
    done = sum(1 for r in d["rows"] if r.get("arms") and all(not isinstance(v, str) for v in r["arms"].values()))
    out["boards"][b] = dict(opens=d["opens"], opens_fully_tried=done, closes=d["closes"], drc=d["drc"], seconds=d["seconds"],
                            laid_first_conn_fail=sum(1 for r in d["rows"] for v in r.get("arms", {}).values()
                                                     if not isinstance(v, str) and all(x[0] == 0 for x in v["res"].values())))
    for k, v in d["closes"].items():
        tot[k] = tot.get(k, 0) + v
out["total"] = dict(closes=tot, of=62)
out["gate"] = "best %d of 62 (<8): stop. v40 order %d, so a plain order gets %.2f of best" % (tot["best"], tot["v40"], tot["v40"] / max(1, tot["best"]))
json.dump(out, open(O + "s1.json", "w"), indent=1)
print(json.dumps(out)[:900])
