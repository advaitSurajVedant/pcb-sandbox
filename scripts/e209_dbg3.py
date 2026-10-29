import json
r = json.load(open("runs/builder/e209/rib/report.json"))
k = 0
for i, b in enumerate(r["bundles"]):
    for f in b.get("fails", []):
        if f["why"] == "wire" and k < 6:
            k += 1
            print(i, b["wires"], b["lane_pitch"], f)
