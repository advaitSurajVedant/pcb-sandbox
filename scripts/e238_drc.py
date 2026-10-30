"""Count kicad-cli DRC violation types of boards; with --clr list what the clearance errors touch.
usage: e238_drc.py <a.json> [<b.json> ...]"""
import collections
import json
import sys

for f in sys.argv[1:]:
    d = json.load(open(f))
    print(f, dict(collections.Counter(v["type"] for v in d["violations"] if v["type"] in ("clearance", "track_width", "shorting_items", "hole_clearance", "copper_edge_clearance", "via_dangling"))))
    k = collections.Counter()
    for v in d["violations"]:
        if v["type"] == "clearance":
            k[tuple(sorted(i["description"].split(" ")[0] for i in v["items"]))] += 1
    print(dict(k))
