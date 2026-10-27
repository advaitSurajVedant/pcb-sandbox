import json
d = json.load(open("runs/builder/e160/s1.json"))
c = sorted((v["total"], k) for k, v in d.items() if v.get("final") == [0, 0, 0])
print(c[:8])
