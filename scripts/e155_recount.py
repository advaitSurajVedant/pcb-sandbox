import sys, json, os
sys.path.insert(0, ".")
from eval import drc, metrics
arm = "runs/e143/e148/pcbench__kitspace_PSLab/e148_arms/plan15"
case = os.path.join(os.environ.get("TMPDIR", "/tmp"), "e155cases/pcbench__kitspace_PSLab/input.kicad_pcb")
res = {}
for f in sorted(os.listdir(arm)):
    if f.endswith(".kicad_pcb") and f != "input.kicad_pcb":
        for tag, rf in (("arm_input", os.path.join(arm, "input.kicad_pcb")), ("referee_rules", case)):
            try:
                s = drc.run(os.path.join(arm, f), rules_from=rf, severity_overrides=metrics.POLICY)
                res[f + "|" + tag] = {k: v for k, v in s.items() if k != "report"}
            except Exception as e:
                res[f + "|" + tag] = str(e)[:100]
json.dump(res, open("runs/builder/e155/psl_recount.json", "w"), indent=1, default=str)
for k, v in res.items():
    print(k, str(v)[:230])
