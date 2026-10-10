"""Informational: which keys do data/manifest.jsonl lines with a role key have? (pcb-gu9)"""
import collections
import json

lines = [json.loads(x) for x in open("data/manifest.jsonl")]
print(collections.Counter(r.get("role") for r in lines))
role = [r for r in lines if "role" in r]
base = set("id source_url license kicad_version sha256_input copper_layers routable_nets level family".split())
print("role lines missing a base key:", sum(1 for r in role if not base <= r.keys()))
full = base | set(["sha256_reference", "pads"])
print("no-role lines missing any of 11:", sum(1 for r in lines if "role" not in r and not full <= r.keys()))
print("total lines:", len(lines))
miss = collections.Counter()
for r in role:
    for k in base - r.keys():
        miss[k] += 1
print("missing base keys on role lines:", dict(miss))
print("role line keys:", sorted(role[0].keys()))
