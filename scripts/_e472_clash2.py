import json, sys, collections
for r in sys.argv[1:]:
    d = json.load(open("runs/builder/e472/s2_%s/dbg_clash.json" % r))
    c = collections.Counter()
    for x in d:
        qi, qj = x["qi"], x["qj"]
        c[(qi[1], qj[1], (round(qi[2] / 10) * 10, round(qi[3] / 10) * 10))] += 1
    print(r, len(d), sorted(c.items(), key=lambda kv: -kv[1])[:6])
