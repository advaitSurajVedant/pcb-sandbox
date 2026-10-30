import json, glob, collections
for f in sorted(glob.glob("runs/autopsy/fr-keepout@v40-e14-c2/dev-v2-rs2/*.json")):
    d = json.load(open(f))
    if not d.get("list"):
        continue
    c = collections.Counter(o["class"] for o in d["list"])
    print(f.split("/")[-1][:60], dict(c))
