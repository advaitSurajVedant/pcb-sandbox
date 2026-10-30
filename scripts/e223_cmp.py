import json, sys
for f in sys.argv[1:]:
    a = json.load(open(f))
    print(f[-30:], a["opens"], sorted((r.get("net"), r.get("cause")) for r in a.get("list", [])))
