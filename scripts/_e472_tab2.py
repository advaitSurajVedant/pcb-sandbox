import json, sys
for r in sys.argv[1:]:
    try:
        d = json.load(open("runs/builder/e472/s2_%s/s1.json" % r))
    except Exception as e:
        print(r, "none", e)
        continue
    s = d["summary"]
    print(r, {k: s.get(k) for k in ("own_clash_pairs", "pad_hit_mm", "pad_hit_lane_mm", "unlaid", "fit_whole")}, "lanes_ok", d["lanes_both_ends_ok"], "sbs", d["sbs_sum_ours"])
    print("  ", [(b["bundle"], b.get("layer"), b.get("ribbon_mm"), b.get("tight")) for b in d["bundles"]])
