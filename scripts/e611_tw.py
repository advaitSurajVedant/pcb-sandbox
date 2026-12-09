"""E611 debug: list track_width violations of a board. usage: e611_tw.py board.kicad_pcb"""
import json, os, subprocess, sys, tempfile
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
o = tempfile.mktemp(suffix=".json")
subprocess.run([R + "/tools/kicad-cli", "pcb", "drc", "--severity-all", "--format", "json", "-o", o, sys.argv[1]], capture_output=True)
d = json.load(open(o))
tw = [v for v in d["violations"] if v["type"] == "track_width"]
print(len(tw))
for v in tw[:4]:
    print(v["description"][:120], [i["description"][:70] for i in v["items"]])
