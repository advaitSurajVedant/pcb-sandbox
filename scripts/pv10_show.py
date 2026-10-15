import json

d = json.load(open("runs/builder/placement-v10/step1/opens.json"))
for b, rr in d.items():
    if b.startswith("TMC"):
        continue
    print("##", b[:28])
    for o in rr["r1"]:
        print(" ", o["net"], " | ".join(",".join(c[:4]) for c in o["comps"]))
