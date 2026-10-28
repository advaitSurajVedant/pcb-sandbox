import json
for b in ["decelerator4030_decelerator4030", "Own-Mailbox-Hardware_mailbox"]:
    for c in ["default", "12", "25", "100"]:
        r = json.load(open(f"runs/builder/e185/rows/{b}__{c}.json"))
        print(b[:8], c, {k: r.get(k) for k in ("connections", "opens", "causes", "partial", "vias", "shorts", "drc", "runtime_s", "budget_s", "error")})
