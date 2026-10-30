"""List clearance errors of a DRC json: nets, actual vs required, position. usage: e238_clr.py <drc.json>"""
import json
import sys

d = json.load(open(sys.argv[1]))
for v in d["violations"]:
    if v["type"] == "clearance":
        print(v["description"][:90], [i["description"][:40] for i in v["items"]], v["items"][0]["pos"])
