import glob
import json

KEYS = ["corridors_placed", "corridors_left", "ribbon_conns", "lane_conns", "direct_conns", "core_total",
        "left_reasons", "whole_dropped_conns", "ribbons_whole"]
for f in sorted(glob.glob("runs/builder/e256/pcbench__*/stats.json")):
    s = json.load(open(f))
    print(f.split("__")[1][:22], {k: s.get(k) for k in KEYS})
