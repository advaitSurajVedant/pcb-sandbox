import json
import sys

p = sys.argv[1]
d = json.load(open(p))
L = d if isinstance(d, list) else d["stages"]
for s in L:
    if s["id"] == "finish":
        s["label"] = "Write the picked placement"
        s["does"] = ("Write the starter board with only the picked layout's part positions; tracks, vias and "
                     "zones exactly as given (the routed trial boards are never written).")
json.dump(d, open(p, "w"))
