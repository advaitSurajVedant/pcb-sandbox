import json
from collections import Counter
r = json.load(open("runs/builder/e542/all.json"))
for s in ("Aleste", "karabas", "P8000"):
    tot = bad = onb = 0
    cl = Counter()
    for t in (1, 2, 3):
        x = r["%s-t%d" % (s, t)]
        for o in x["opens"]:
            tot += 1
            if o["bundle"] is None:
                continue
            onb += 1
            b = x["bundles"][o["bundle"]]
            if (b["designer_mm"] or 0) > 0 and b["ours_mm"] < 0.5 * b["designer_mm"]:
                bad += 1
                cl[o["e539"]] += 1
    print(s, "opens", tot, "on bundle", onb, "on poorly kept", bad, dict(cl))
