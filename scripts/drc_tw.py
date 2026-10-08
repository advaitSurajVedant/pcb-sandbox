"""Summarise track_width violations of a kicad-cli DRC json: python -m scripts.drc_tw <drc.json>."""
import collections
import json
import sys

rep = json.load(open(sys.argv[1]))
vs = [v for v in rep.get("violations", []) if v.get("type") == "track_width"]
print(len(vs), "track_width;", collections.Counter(v["description"] for v in vs).most_common(4))
for v in vs[:3]:
    print(json.dumps(v)[:300])
