import json, sys, collections
from pathlib import Path
sys.path.insert(0, ".")
from eval import drc, metrics
R = Path("runs/eval/fr-keepout@v40-e13-c1/dev-v2-rs2")
sv = json.load(open("runs/builder/e171/survey.json"))
res = {}
for k in sv:
    d = R / ("pcbench__" + k) / "s0"
    r = drc.run(d / "routed.kicad_pcb", rules_from=d / "input.kicad_pcb", severity_overrides=metrics.POLICY, return_report=True)
    v = [x for x in r["report"]["violations"] if x["severity"] == "error"]
    c = collections.Counter(x["type"] for x in v)
    res[k] = {"total": len(v), "hole_clearance": c.get("hole_clearance", 0), "clearance": c.get("clearance", 0), "types": dict(c)}
    print(k[:30], len(v), c.get("hole_clearance", 0), c.get("clearance", 0), flush=True)
t = json.load(open("runs/builder/e171/table.json")); t["v40_e13_on_survey_boards"] = res
json.dump(t, open("runs/builder/e171/table.json", "w"), indent=1)
