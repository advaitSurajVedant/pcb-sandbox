"""usage: scripts/bundle_core_viol.py <step dir> <board id suffix> [...]: print the track-related DRC violations of the core output."""
import json
import sys

for b in sys.argv[2:]:
    p = "%s/pcbench__%s/drc_core.json" % (sys.argv[1], b)
    base = {(v["type"], json.dumps(v["items"][0].get("pos"), sort_keys=True))
            for v in json.load(open(p.replace("drc_core", "drc_in")))["violations"] if v.get("items")}
    n = 0
    for v in json.load(open(p))["violations"]:
        if v["type"] in ("shorting_items", "clearance", "copper_edge_clearance") and n < 6:
            if (v["type"], json.dumps(v["items"][0].get("pos"), sort_keys=True)) in base:
                continue
            n += 1
            print(b[:5], v["type"], v["description"][:70], [(i["description"][:60], i["pos"]) for i in v["items"]][:2])
