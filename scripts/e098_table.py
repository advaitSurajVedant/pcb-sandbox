import json
d = json.load(open("runs/builder/e098/dry.json"))
for b, r in d.items():
    if b.startswith("D003"):
        print(r)
        continue
    for k, v in r.items():
        if k.startswith("w"):
            print(b[:8], k, v["nets_laid"], v["our_mm"], v["on_designer_layer"], v["overlap_mm"])
