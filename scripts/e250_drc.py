"""E250: kicad-cli DRC of the input and the literal boards: counts by type"""
import collections
import json
import subprocess

R = "runs/builder/e250/DE"
for tag, f in (("input", f"{R}/plain_input.kicad_pcb"), ("literal_alone", f"{R}/literal_alone.kicad_pcb"), ("literal", f"{R}/literal.kicad_pcb")):
    o = f.replace(".kicad_pcb", "_drc.json")
    subprocess.run(["tools/kicad-cli", "pcb", "drc", "--format", "json", "--severity-all", "-o", o, f], capture_output=True, timeout=300)
    d = json.load(open(o))
    c = collections.Counter(v["type"] for v in d["violations"])
    print(tag, dict(c))
