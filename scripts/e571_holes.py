"""E571: name hole_clearance hits on a board. usage: e571_holes.py board.kicad_pcb"""
import json, subprocess, sys, tempfile, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
o = tempfile.mktemp(suffix=".json")
subprocess.run([R + "/tools/kicad-cli", "pcb", "drc", "--severity-all", "--format", "json", "-o", o, sys.argv[1]], capture_output=True)
d = json.load(open(o))
for v in d["violations"]:
    if v["type"] == "hole_clearance":
        print(v["description"][:140])
        for i in v["items"]:
            print("  ", i["description"][:90], i["pos"])
