import json, collections
for arm, d in (("S", "e240S"), ("DE", "e241DE")):
    t = json.load(open(f"runs/builder/{d}/trace.json"))
    for mode in ("alone", "sequence"):
        if mode not in t:
            print(arm, mode, "missing", list(t)); continue
        bus = collections.OrderedDict()
        for x in t[mode]:
            b = bus.setdefault(str(x["bundle"]), [0, 0])
            b[0] += 1; b[1] += x["laid"]
        print(arm, mode, sum(v[1] for v in bus.values()), "of", sum(v[0] for v in bus.values()),
              {k: f"{v[1]}/{v[0]}" for k, v in bus.items()})
