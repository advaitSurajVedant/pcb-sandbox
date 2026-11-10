import json
S = {("J5", "RN5"), ("J6", "U2"), ("J5", "U6"), ("RN5", "U6")}
for x in json.load(open("/home/advait/pcb-sandbox/runs/builder/e488/kb_bundles.json")):
    if (x["a"], x["b"]) in S:
        print(x["a"], x["b"], x["wires"], x["nets"], x["designer_mm"], x["ours_mm"], x["designer_vias"])
