import json, subprocess, os
R = "/home/advait/pcb-sandbox/runs/builder/e279/c/srambo/"
for t in ("off", "on"):
    out = R + t + "/drc.json"
    subprocess.run(["/home/advait/pcb-sandbox/tools/kicad-cli", "pcb", "drc", "--severity-error", "--format", "json", "-o", out, R + t + "/routed.kicad_pcb"], capture_output=True)
    d = json.load(open(out))
    types = {}
    for v in d["violations"]:
        types[v["type"]] = types.get(v["type"], 0) + 1
    print(t, len(d["violations"]), "unconnected", len(d.get("unconnected_items", [])), types)
