import sys, json
from pathlib import Path
sys.path.insert(0, ".")
from eval import drc, metrics
from router.fr_keepout import fallback
d = Path(sys.argv[1])
r = drc.run(d / "routed.kicad_pcb", rules_from=d / "input.kicad_pcb", severity_overrides=metrics.POLICY, return_report=True)
for v in r["report"]["unconnected_items"]:
    print([ (i["description"][:70], i["pos"]) for i in v["items"]])
