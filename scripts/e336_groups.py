import json, sys
for b in ("kitspace_Control_20Board", "karabas-nano_karabas-nano-revB"):
    for v in sys.argv[1:]:
        l = json.loads(open("runs/builder/e336/work/%s/%s/lay.json" % (b, v)).read().strip().splitlines()[-1])
        print(b[:8], v, [(g["wires"], g.get("laid"), g.get("why"), g.get("run_mm")) for g in l["groups"]])
