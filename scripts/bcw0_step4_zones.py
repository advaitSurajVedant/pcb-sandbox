"""pcb-bcw0 step 4 part 1: zones in the starter input vs routed output vs designer raw."""
import json
import re
from pathlib import Path

R = Path("runs")
S = R / "wt/e10-v34-r1/runs/suites/dev-v2"
B = {"mppt": "mppt-2420-hc_mppt-2420-hc", "pwm": "pwm-2420-lus_pwm-2420-lus"}


def zones(p):
    t = Path(p).read_text()
    d = {}
    for m in re.finditer(r'^\s*\(zone\b.*?\(net_name ("[^"]*"|\S+?)\)\s*\(layers? ("?[\w.]+"?)', t, re.M):
        k = f"{m.group(1)}|{m.group(2)}"
        d[k] = d.get(k, 0) + 1
    return d, len(re.findall(r"^\s*\((?:segment|via)\b", t, re.M))


res = {}
for k, b in B.items():
    paths = {"input": S / ("pcbench__" + b) / "input.kicad_pcb",
             "routed": R / "builder/pcb-bcw0/step3" / ("pcbench__" + b) / "routed.kicad_pcb",
             "raw": R / "fixtures" / b / "raw.kicad_pcb"}
    res[k] = {n: zones(p) for n, p in paths.items()}
print(json.dumps(res, indent=0)[:3000])
