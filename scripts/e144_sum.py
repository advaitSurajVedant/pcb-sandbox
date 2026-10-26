import json
r = [x for x in json.load(open("runs/builder/e144/bundles.json")) if "error" not in x]
err = len(json.load(open("runs/builder/e144/bundles.json"))) - len(r)
def agg(rows):
    return {"boards": len(rows), "old_bundles": sum(x["old_bundles"] for x in rows), "old_conns": sum(x["old_conns"] for x in rows),
            "new_bundles": sum(x["new_bundles"] for x in rows), "new_conns": sum(x["new_conns"] for x in rows),
            "new_one_layer": sum(x["new_one_layer"] for x in rows), "bundle_nets": sum(x["bundle_nets"] for x in rows),
            "designer_one_layer": sum(x["designer_one_layer"] for x in rows),
            "designer_vias_on_bundle_nets": sum(x["designer_vias_on_bundle_nets"] for x in rows),
            "boards_with_old": sum(1 for x in rows if x["old_bundles"]), "boards_with_new": sum(1 for x in rows if x["new_bundles"])}
res = {"errors": err, "all": agg(r)}
for lo, hi in ((0, 50), (50, 150), (150, 400), (400, 10**6)):
    res[f"{lo}-{hi}"] = agg([x for x in r if lo <= x["size"] < hi])
json.dump(res, open("runs/builder/e144/summary.json", "w"), indent=1)
for k, v in res.items():
    print(k, v)
