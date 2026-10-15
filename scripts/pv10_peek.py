import json, glob, sys
R = "/home/advait/pcb-sandbox/runs/builder/placement-v10/step1/"
for l in open(R + "rows.jsonl"):
    r = json.loads(l)
    if r["board"].startswith("ThinkerShield"):
        t = r["tiers"]
        print(list(t.keys()))
        for k, v in t.items():
            print(k, str(v)[:160])
        break
for p in glob.glob(R + "r1/ThinkerShield*/*"):
    print(p.split("/")[-1])
