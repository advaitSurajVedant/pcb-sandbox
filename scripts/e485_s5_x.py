import json
r = json.load(open("runs/builder/e485/rescore.json"))
for a in "BC":
    cr = set(open("runs/builder/e485/crossers_%s.txt" % a).read().split("\n")) - {""}
    on = set(r[a]["open_nets"])
    print(a, len(cr), "open nets", len(on), "planned crossers among open nets", len(cr & on))
print({a: (r[a]["drc"]["errors"], r[a]["drc"]["shorts"]) for a in r})
print("A&B open nets", len(set(r["A"]["open_nets"]) & set(r["B"]["open_nets"])), "A&C", len(set(r["A"]["open_nets"]) & set(r["C"]["open_nets"])))
