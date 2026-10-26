import json, collections
O = "/home/advait/pcb-sandbox/runs/builder/e119/"
r = json.load(open(O + "vip_m3.json")); d = json.load(open(O + "drc1_m3.json"))
out = {}
for n, v in r.items():
    des = v.get("designer") or []
    out[n] = {"via": v["exit_kind"], "laid_alone": v["laid_alone"], "drc": d.get(n, "not_run"), "vias_total": v["vias"],
              "designer_via_within_1mm": [p["via_within_1mm"] for p in des]}
json.dump(out, open(O + "vip.json", "w"), indent=1)
print(collections.Counter(x["via"] for x in out.values()), sum(1 for x in out.values() if x["laid_alone"] and x["drc"] == {}))
