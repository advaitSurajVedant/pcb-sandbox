"""E375: register fr-keepout-v62 (v61 stages, plan dir data/trunks-v62)."""
import json, subprocess, sys
ROOT = "/home/advait/pcb-sandbox"
d = json.loads(subprocess.run(["python3", "tools/lab.py", "version", "stages", "fr-keepout-v61"], cwd=ROOT,
                              capture_output=True, text=True).stdout)
for s in d:
    pr = s.get("params") or {}
    if "plan_dir" in pr:
        pr["plan_dir"] = "data/trunks-v62"
        pr["boards_with_plan"] = "Aleste (484 segments, S-shape lay, 54 nets), karabas-nano (139 segments, as v61)"
        s["does"] = s.get("does", "") + " v62: the Aleste plan is the E375 S-shaped lay."
        print(s["id"])
json.dump(d, open(ROOT + "/runs/builder/e375/stages62.json", "w"))
r = subprocess.run(["python3", "tools/lab.py", "version", "add", "fr-keepout-v62", "--parent", "fr-keepout-v61", "--exp", "E375",
                    "--summary", "v61 with Aleste's stored bus plan replaced by a new lay that also tries S-shaped wires through pad gaps (44 groups laid against 19); karabas-nano keeps v61's plan.",
                    "--stages", ROOT + "/runs/builder/e375/stages62.json"], cwd=ROOT, capture_output=True, text=True)
print(r.stdout[-300:], r.stderr[-300:])
