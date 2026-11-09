import json, sys, statistics as st, collections
src = sys.argv[1]; d = "runs/builder/e473/%s/" % src
s = json.load(open(d + "s1_nets.json"))["summary"]
print(src, {k: s[k] for k in ("own_clash_pairs", "pad_hit_mm", "pad_hit_lane_mm", "total", "fit_whole", "fit_fan_only", "ribbon_mm", "designer_mm", "vias")})
print("sbs", s["side_by_side"])
f = json.load(open(d + "fans.json"))
print({k: f[k] for k in ("skipped", "arcs", "n_pieces", "n_vias", "unchained_pins")})
by = collections.defaultdict(list)
for x in f["fans"]: by[x["ref"]].append(x)
for r, l in sorted(by.items()):
    print(r, len(l), "stub", st.median(x["stub"] for x in l), "depth", st.median(x["depth"] for x in l), "vias", sum(x["vias"] for x in l),
          "fanL", collections.Counter(tuple(x["layers"]) for x in l).most_common(2), "laneL", collections.Counter(x["lane_layer"] for x in l).most_common(2))
