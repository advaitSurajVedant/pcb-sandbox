import json, collections
out = {}
for n in ("kitspace_120-channel-test-board", "kitspace_PSLab"):
    w = "runs/builder/e176/" + n
    p = json.load(open(w + "/plan.json"))
    d = json.load(open(w + "/drc.json"))
    c = collections.Counter()
    k = collections.Counter()
    for v in d.get("violations", []):
        c[v["type"]] += 1
        if v["type"] == "solder_mask_bridge":
            k["+".join(sorted(i["description"].split()[0] for i in v["items"]))] += 1
    out[n] = {"laid": p["pass1"] + p["pass2_lattice"] + p["pass2_alone"], "total": p["connections"],
              "floor": p["mask_floor"], "drc": dict(c), "bridge_kinds": dict(k)}
json.dump(out, open("runs/builder/e176/s1.json", "w"), indent=1)
print(json.dumps(out))
