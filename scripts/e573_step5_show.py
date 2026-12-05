import json
r = json.load(open("runs/e573/step5.json"))
c = r["C1"]
for k in ("designer_vias_total", "ours_vias_total", "designer_zones", "designer_via_nets", "thru_pads_nets"):
    print(k, c[k])
for o in c["opens"]:
    print(o["net"], o["power"], o["ours"]["layers"], o["designer"]["layers"], o["designer"]["vias"], o["designer"]["zone_layers"], o["designer"]["mm"])
c = r["C2"]
print("C2", c["needless"], c["designer_needless"], c["bundles"], c["score"])
for n in c["nets"]:
    print(n["net"], n["n"], n["in_bundle"], n["ours"]["layers"], n["ours"]["mm"], n["designer"]["layers"], n["designer"]["vias"])
c = r["C3"]
print("C3", c["score"], c["kept"], c["designer_mm"])
for x in sorted(c["list"], key=lambda x: -x["lost"])[:6]:
    print(x)
