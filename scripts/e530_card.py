import json, subprocess, os, sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1]))
from pathlib import Path
os.environ.update(PCB_E329="1", E329_PLAN_DIR="data/trunks")
from router.fr_keepout import trunk_fix
inp = "data/boards/%s/input.kicad_pcb"
b = [p for p in Path("data/boards").glob("*karabas*/input.kicad_pcb")][0]
a = trunk_fix.plan_for(str(b))
os.environ["PCB_E530_NOTRUNK"] = "1"
n = trunk_fix.plan_for(str(b))
print("plan without flag:", bool(a), "with flag:", n)
head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
card = dict(run_id="2026-11-13-builder-3c355-fr-keepout-v70", role="builder", task="pcb-3c355", experiment="E530", version="fr-keepout-v70",
            hypothesis="v69 with stored trunks off: karabas opens at least 6 fewer seed-summed, shorts 0, DRC no worse, no board loses clean",
            commit=head + " + working tree", config=dict(switch="PCB_E530_NOTRUNK=1 via router.fr_keepout.v70", parent="fr-keepout-v69"),
            dataset="dev-v2 trunk boards + canaries", seeds=[0], budget=dict(wall_s=0, gpu_h=0), used=dict(wall_s=60, gpu_h=0),
            outputs=["router/fr_keepout/v70.py", "router/candidates/fr-keepout-v70.json", "runs/builder/e530/trunk_boards.md"],
            informational=dict(flag_check=dict(plan_without=bool(a), plan_with=n)))
Path("registry/runs/2026-11-13-builder-3c355-fr-keepout-v70.json").write_text(json.dumps(card, indent=1))
with open("registry/pending.txt", "a") as f:
    f.write("fr-keepout-v70\n")
