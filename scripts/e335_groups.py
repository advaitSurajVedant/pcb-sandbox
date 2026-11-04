import json, sys
b = sys.argv[1]
for v in sys.argv[2:]:
    d = json.loads(open("runs/builder/e335/work/%s/%s/lay.json" % (b, v)).read().strip().splitlines()[-1])
    print(v, [(g.get("wires"), g.get("laid"), g.get("layer"), g.get("why"), g.get("length_mm")) for g in d["groups"]])
