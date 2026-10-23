import json
import sys

for b in sys.argv[1:]:
    p = json.load(open("runs/suites/dev-v2/pcbench__" + b + "/input.kicad_pro"))
    print(b)
    for c in p["net_settings"]["classes"]:
        print(" ", c["name"], c["track_width"], c["clearance"], c["via_diameter"], c["via_drill"])
