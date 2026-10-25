import json
rows = [json.loads(l) for l in open("runs/builder/e077/e106dry106/rows.jsonl")]
keys = ("board", "arm", "bus_nets", "kept_nets", "kept_segments", "kept_vias", "kept_share", "pads", "pads_no_via",
        "clash", "dry_shorts", "drc_error")
out = [{k: r.get(k) for k in keys} for r in rows if r.get("arm") in ("FO", "TR")]
json.dump(out, open("runs/builder/e106/dry.json", "w"), indent=1)
for o in out:
    print(o)
