import sys, json
sys.path.insert(0, ".")
import router.bundle_finish.finish as F
r = F.drc("runs/builder/e101/after/P8000.kicad_pcb.n.kicad_pcb")
base = F.drc("runs/builder/e101/after/P8000.kicad_pcb")
bp = {json.dumps(v["items"][0]["pos"]) for v in base["violations"] if v["type"] == "hole_clearance"}
k = 0
for v in r["violations"]:
    if v["type"] == "hole_clearance" and json.dumps(v["items"][0]["pos"]) not in bp and k < 6:
        k += 1
        print(v["description"][:150], [i["description"][:50] for i in v["items"]], v["items"][0]["pos"])
