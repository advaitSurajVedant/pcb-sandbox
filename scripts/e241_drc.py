"""E241: kicad-cli DRC of the input and the S / DE sequence boards, counts of the E238 types"""
import collections
import json
import subprocess

R = "runs/builder"
for tag, f in (("input", f"{R}/e241DE/plain_input.kicad_pcb"), ("S", f"{R}/e240S/sequence.kicad_pcb"), ("DE", f"{R}/e241DE/sequence.kicad_pcb")):
    o = f.replace(".kicad_pcb", "_drc.json")
    subprocess.run(["tools/kicad-cli", "pcb", "drc", "--format", "json", "--severity-all", "-o", o, f], capture_output=True, timeout=300)
    d = json.load(open(o))
    c = collections.Counter(v["type"] for v in d["violations"])
    print(tag, {k: c[k] for k in ("clearance", "track_width", "shorting_items", "hole_clearance", "via_dangling") if c[k]})
