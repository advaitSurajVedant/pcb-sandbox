"""E498 s4: per-arm opens listing, in/out of capacitor-row region (net name Net-(C*-Pad1) = region proxy), vias, DRC."""
import json, re, subprocess, sys
from pathlib import Path
O = Path("/home/advait/pcb-sandbox/runs/builder/e498")
res = {}
for a in "ADR":
    txt = (O / a / "autopsy.json").read_text()
    lines = [l for l in txt.splitlines() if re.match(r"\s+(wires|via|free|walled)\s", l)]
    inn = [l for l in lines if re.search(r"Net-\(C\d+-Pad", l)]
    res[a] = dict(total=len(lines), region=len(inn), outside=len(lines) - len(inn),
                  outside_nets=[l.split()[1] for l in lines if l not in inn])
    d = O / a / "drc.json"
    subprocess.run(["tools/kicad-cli", "pcb", "drc", "--format", "json", "-o", str(d), str(O / a / "routed.kicad_pcb")],
                   cwd="/home/advait/pcb-sandbox", capture_output=True)
    try:
        j = json.loads(d.read_text())
        v = j.get("violations", [])
        res[a]["drc_err"] = sum(1 for x in v if x.get("severity") == "error")
        res[a]["unconnected"] = len(j.get("unconnected_items", []))
    except Exception as e:
        res[a]["drc_err"] = "ERR " + str(e)[:50]
print(json.dumps(res)[:1800])
