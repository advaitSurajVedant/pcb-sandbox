import json
d = json.load(open("/home/advait/pcb-sandbox/runs/builder/pool-v2-route/rgb-strip-controller__autosave-rgb-strip/wd/row.json"))
t = d["tiers"]
print(list(t))
for k, v in t.items():
    if isinstance(v, dict):
        print(k, json.dumps(v)[:600])
