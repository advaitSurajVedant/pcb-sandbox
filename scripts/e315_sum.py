import json, sys
j = json.loads(open("runs/builder/e315/L/lay.out").read().strip().splitlines()[-1])
g = j["groups"]
print("groups", len(g), "laid", j["laid"], "wires", j["wires"], "via_lanes", sum(1 for l in j["lanes"] if l.get("pts2")), "vias", sum(1 for l in j["lanes"] if l.get("via")))
for r in j["rows"]:
    print(r)
print("unlaid", [(x.get("part"), x.get("wires"), x.get("why")) for x in g if not x.get("laid")][:12])
print("dbg", j["dbg"][:8])
