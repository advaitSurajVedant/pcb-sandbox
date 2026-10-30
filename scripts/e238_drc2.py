"""count the non-input DRC types of laid boards and list hole violations. usage: e238_drc2.py <drc.json>..."""
import collections
import sys
import json

KEEP = ("track_dangling", "hole_to_hole", "holes_co_located", "silk_edge_clearance")
for f in sys.argv[1:]:
    d = json.load(open(f))
    cnt = collections.Counter(v["type"] for v in d["violations"])
    print(f, {k: cnt[k] for k in KEEP if cnt[k]})
    for v in d["violations"]:
        if v["type"] in ("hole_to_hole", "holes_co_located"):
            print(" ", v["type"], [i["description"][:50] for i in v["items"]], v["items"][0]["pos"])
