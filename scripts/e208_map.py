"""Build the v57 stage map from e190-v1's: python3 scripts/e208_map.py <in.json> <out.json>"""
import json, sys
d = json.load(open(sys.argv[1]))
for s in d:
    if s["id"] == "freerouting":
        s["does"] += " Widening to net width uses v40's rule (legacy)."
        s.setdefault("params", {})["widen_rule"] = "v40 (legacy)"
json.dump(d, open(sys.argv[2], "w"))
