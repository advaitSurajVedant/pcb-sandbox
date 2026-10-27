import sys,json,collections
sys.path.insert(0,".")
from eval import drc, metrics
r=drc.run("runs/builder/e166/ExG-A/routed.kicad_pcb",rules_from="runs/builder/e166/ExG-A/input.kicad_pcb",severity_overrides=metrics.POLICY,return_report=True)
v=r["report"]["violations"]
print(collections.Counter((x["type"],x["severity"]) for x in v))
c=[x for x in v if x["type"]=="clearance"][0]
print(json.dumps(c)[:900])
