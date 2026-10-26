import json, sys
d = json.load(open(sys.argv[1]))
v = d.get("violations", [])
sh = [x for x in v if x.get("type") == "shorting_items"]
print(sys.argv[2], "violations", len(v), "shorting_items", len(sh))
