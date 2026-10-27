"""E170: break down P8000 arm A DRC errors by hole/edge/courtyard. -> runs/builder/e170/holes.json"""
import json, re, sys, collections
from pathlib import Path
sys.path.insert(0, ".")
from eval import drc, metrics
A = Path("runs/builder/e168/P8000-A"); OUT = Path("runs/builder/e170")
r = drc.run(A/"routed.kicad_pcb", rules_from=A/"input.kicad_pcb", severity_overrides=metrics.POLICY, return_report=True)
viol = [v for v in r["report"]["violations"] if v["severity"] == "error"]
(OUT/"viol.json").write_text(json.dumps(viol))
c = collections.Counter(v["type"] for v in viol)
print(dict(c))
for t in c:
    ex = [v for v in viol if v["type"] == t][0]
    print(t, ex["description"][:150], [i["description"][:80] for i in ex["items"]])
