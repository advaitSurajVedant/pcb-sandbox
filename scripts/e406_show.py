import json
d = json.load(open("/home/advait/pcb-sandbox/runs/builder/e406/causes.json"))
for wi in range(3):
    base = {(c["net"], c["class"]) for c in d[f"w{wi}_base"]}
    for c in d[f"w{wi}_t300"]:
        tag = "orig" if (c["net"], c["class"]) in base else "NEW "
        print(wi, tag, c["class"], c["net"], c["mm"], [round(v) for v in c["at"]], c["blockers"])
