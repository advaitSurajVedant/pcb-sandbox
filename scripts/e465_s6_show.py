import json
d = json.load(open("runs/builder/e465/s6.json"))
print("unmapped", d["unmapped"])
l = d["lay"]
print("lay", round(sum(l["sbs"].values()), 1), {k: v for k, v in l["present"].items()}, l["sbs"])
for arm in ("e465", "e465mov", "plain"):
    for s, v in d[arm].items():
        p = v.get("present")
        pp = sum(x[0] for x in p.values()) if p else "-"
        print(arm[:6], s.replace(".kicad_pcb", "")[-14:], round(sum(v["sbs"].values()), 1), pp, {k: round(x, 0) for k, x in v["sbs"].items()})
