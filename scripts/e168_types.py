import sys, collections
sys.path.insert(0, ".")
from eval import drc, metrics
for a in "ABC":
    d = f"runs/builder/e168/P8000-{a}"
    r = drc.run(d + "/routed.kicad_pcb", rules_from=d + "/input.kicad_pcb", severity_overrides=metrics.POLICY, return_report=True)
    v = r["report"]["violations"]
    print(a, dict(collections.Counter(x["type"] for x in v if x["severity"] == "error")))
    if a == "A":
        e = [x for x in v if x["severity"] == "error"][0]
        print(e["description"], [i["description"] for i in e["items"]])
