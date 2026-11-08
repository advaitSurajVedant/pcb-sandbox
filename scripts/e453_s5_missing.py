import json, collections
key = lambda x: (tuple(x["m"]), tuple(x["T"]))
def grp(p):
    g = collections.OrderedDict()
    for x in json.load(open(p))["rows"]:
        g.setdefault(key(x), []).append(x)
    return g
bd = grp("runs/builder/e453/base.json"); dec = grp("runs/builder/e453/s4.json")
bok = [k for k, v in bd.items() if all(y.get("viol") == 0 for y in v if "viol" in y) and any("viol" in y for y in v)]
for k in bok:
    if not (k in dec and any(x.get("viol") == 0 for x in dec[k])):
        print("MISSING", k, "in_s4:", k in dec, [(x.get("var"), x.get("viol"), x.get("shape_hits")) for x in dec.get(k, [])][:4])
        print("base rows", [[x.get(a) for a in ("var", "viol", "nobend")] for x in bd[k]][:4])
