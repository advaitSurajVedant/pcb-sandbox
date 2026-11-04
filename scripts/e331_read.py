import json, collections
g = json.load(open("runs/builder/e331/grid.json"))
d = collections.defaultdict(list)
for r in g: d[(r["board"], r["cost"])].append(r)
print("board cost opens mean spread via wires free walled vias budget")
for k, rs in sorted(d.items()):
    o = [r.get("opens") for r in rs]
    c = [r.get("causes") or {} for r in rs]
    v = [(r.get("vias") or {}).get("ours") for r in rs]
    print(k, o, sum(o)/len(o), max(o)-min(o), [x.get("via") for x in c], [x.get("wires") for x in c], [x.get("free") for x in c], [x.get("walled") for x in c], v, rs[0]["budget_s"])
