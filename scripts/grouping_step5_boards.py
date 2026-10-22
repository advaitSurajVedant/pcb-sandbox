import json, os
sp = json.load(open("data/grouping/split.json"))
val = sorted(k for k, v in sp.items() if v == "val")
dev = set(os.listdir("runs/eval/fr-keepout@v34-e10-r1/dev-v2-rs2"))
m = json.load(open("data/manifests/dev-v2.json"))
print(type(m).__name__, str(m)[:200])
print(len(val), val[:3])
print(sorted(set(val) & dev))
