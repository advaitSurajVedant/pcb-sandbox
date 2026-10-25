import json, subprocess, sys, collections
f = sys.argv[1]
o = f.replace(".kicad_pcb", "-drc.json")
subprocess.run(["tools/kicad-cli", "pcb", "drc", "--format", "json", "--severity-error", "--output", o, f], capture_output=True, text=True, timeout=500)
d = json.load(open(o))
print(dict(collections.Counter(v["type"] for v in d["violations"])))
