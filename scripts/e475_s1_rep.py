import json, sys, collections
for m in sys.argv[1:]:
    d = "runs/builder/e475/s1/row%s/" % m
    s = json.load(open(d + "s1_nets.json"))["summary"]
    cl = json.load(open(d + "dbg_clash.json"))
    k = collections.Counter()
    for x in cl:
        k[("F" if x["qi"][1] else "L") + ("F" if x["qj"][1] else "L")] += 1
    print(m, "clash", s["own_clash_pairs"], dict(k), "pad_hit", s["pad_hit_mm"], s["pad_hit_lane_mm"], "vias", s["vias"])
    print("  sbs", s["side_by_side"])
    L = json.load(open("runs/builder/e475/s1/row%s_laid.json" % m))
    print("  laid", sum(r["laid"] for r in L), "/", sum(r["n"] for r in L), [r["fail"] for r in L if r["fail"]])
    if cl: print("  sample", json.dumps(cl[0])[:300])
