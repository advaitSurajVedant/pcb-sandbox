import json, sys
p = json.load(open("runs/e589/plan.json"))
for k, b in p["boards"].items():
    print(k, "big", len(b["big"]), "differ", b["n_differ"], "pair", json.dumps(b["pairwise_differ"]))
for x in p["layouts"]:
    print(x["board"][:6], x["arm"], x["setting"], "p0", x["p0"], "exact", x.get("pin_exact"), "dfree", x.get("differs_from_free"),
          "npin", len(x["pinned"]), "route", x.get("route"), x["p0_reasons"][:1])
