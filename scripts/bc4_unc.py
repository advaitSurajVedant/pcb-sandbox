import json
import sys

for b in sys.argv[2:]:
    d = json.load(open("runs/builder/bundle-core/" + sys.argv[1] + "/pcbench__" + b + "/drc.json"))
    print(b)
    for u in d.get("unconnected_items", [])[:3]:
        print("  U", [i["description"][:60] for i in u["items"]])
    for v in d["violations"][:2]:
        print("  V", v["type"], [i["description"][:60] for i in v["items"]])
