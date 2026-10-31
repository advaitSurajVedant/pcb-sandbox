import json,glob
for f in sorted(glob.glob("runs/builder/e282/*.json")):
    d=json.load(open(f)); t=d.pop("top10"); print(json.dumps(d))
    for x in t: print("  ",x)
