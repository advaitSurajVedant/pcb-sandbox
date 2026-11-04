import json, sys, os, glob
sys.path.insert(0, ".")
os.environ["PCB_E329"] = "1"
from router.fr_keepout import trunk_fix

src = "runs/builder/e332/karabas-nano_karabas-nano-revB"
if len(sys.argv) < 2:
    k = json.load(open(src + "/kept_all.json"))
    key = trunk_fix.board_key(src + "/input.kicad_pcb")
    k["board_key"] = key
    k["board"] = "karabas-nano_karabas-nano-revB"
    json.dump(k, open("data/trunks/%s.json" % key, "w"))
    print("wrote", key, len(k["segments"]))
else:
    rows = []
    for f in sorted(glob.glob("runs/eval/fr-keepout@v57-e14-c2/dev-v2-rs2/*/s0/input.kicad_pcb")):
        p = trunk_fix.plan_for(f)
        n = len(json.load(open(p))["segments"]) if p else 0
        rows.append((f.split("/")[-3].replace("pcbench__", ""), bool(p), n))
    print(len(rows), "boards")
    for r in rows:
        if r[1]:
            print(r)
    print("without plan:", sum(1 for r in rows if not r[1]))
