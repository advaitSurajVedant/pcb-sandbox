import json, sys
r = json.load(open("runs/builder/e571/" + (sys.argv[1] if len(sys.argv) > 1 else "replay.json")))
print(len(r))
for k, v in r.items():
    print(k, {a: [b.get("n_opens"), b.get("kept"), b.get("opens_after"), b.get("new_types"), b.get("error"), b.get("s")] for a, b in v.items()})
