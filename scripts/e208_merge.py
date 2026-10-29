import json, glob
r = []
for f in sorted(glob.glob("runs/builder/e208/arms-r*.json")):
    r += json.load(open(f))
json.dump(r, open("runs/builder/e208/arms.json", "w"), indent=1)
print(len(r))
