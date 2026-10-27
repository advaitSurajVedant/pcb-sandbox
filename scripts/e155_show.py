import json
d = json.load(open("runs/builder/e155/s3.json"))
for b, v in d.items():
    print(b[8:30], v["drc"]["errors"], v["drc"]["shorts"], v["drc"]["unconnected"], v["partial"].get("connections"), v["partial"].get("done"))
