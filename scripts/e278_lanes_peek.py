import json
d = json.load(open("runs/builder/e278/c/srambo/on/fr-work/lanes.json"))
print(len(d), [(k, v if k != "pts" else v[:3]) for k, v in d[0].items()])
print([(l["layer"], [round(c, 1) for c in l["pts"][0]]) for l in d[:12]])
