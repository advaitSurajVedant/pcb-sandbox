import json, sys, collections
for m in sys.argv[1:]:
    d = "runs/builder/e474/s4/row%s/" % m
    s = json.load(open(d + "s1_nets.json"))["summary"]
    k = collections.Counter()
    for x in json.load(open(d + "dbg_clash.json")):
        k[("F" if x["qi"][1] else "L") + ("F" if x["qj"][1] else "L")] += 1
    kk = dict(LL=k["LL"], FF=k["FF"], FL=k["FL"] + k["LF"])
    print(m, "clash", s["own_clash_pairs"], kk, "pad_hit", s["pad_hit_mm"], s["pad_hit_lane_mm"], "fit", s["fit_whole"], "fan", s["fit_fan_only"], "vias", s["vias"])
    print("  sbs", s["side_by_side"])
    L = json.load(open("runs/builder/e474/s4/row%s_laid.json" % m))
    print("  laid", sum(r["laid"] for r in L), "/", sum(r["n"] for r in L), json.load(open("runs/builder/e474/s4/row%s_extra.json" % m)))
