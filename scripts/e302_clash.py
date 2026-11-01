import json, sys, re
d = json.load(open(sys.argv[1]))
out = set()
for x in d["violations"]:
    if x["type"] in ("tracks_crossing", "clearance", "shorting_items"):
        ns = set()
        for it in x["items"]:
            m = re.search(r"\[([^\]]+)\]", it["description"])
            ns.add(m.group(1) if m else it["description"][:30])
        out.add((x["type"], tuple(sorted(ns))))
for o in sorted(out): print(o)
