import json
d = json.load(open("runs/builder/e204/karabas/arms.json"))
for r in d["runs"]:
    print({k: r.get(k) for k in ("arm", "run", "via_nets", "designer_vias_on_nets", "offered", "dropped_illegal", "dsn_wire_types", "drc_new_types")})
