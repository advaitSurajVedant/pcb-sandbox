import json, sys
r = json.load(open("runs/builder/e250/DE/" + sys.argv[1]))["bundles"]
for b in r:
    if b["laid"] < b["wires"]:
        print(b["idx"], b["nets"][0], str(b["fails"])[:150])
