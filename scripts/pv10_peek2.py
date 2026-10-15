import json
R="runs/builder/placement-v10/step1/r1/ThinkerShield_ThinkerShield/"
for l in open("runs/builder/placement-v10/step1/rows.jsonl"):
    r=json.loads(l)
    if r["board"].startswith("ThinkerShield"):
        print(json.dumps(r["tiers"]["detail"])[:1500]);break
d=json.load(open(R+"routed.required.json"))
print(type(d), list(d)[:8] if isinstance(d,dict) else d[:2])
