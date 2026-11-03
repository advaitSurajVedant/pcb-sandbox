"""E321: DRC of the lanes-only board against the bare input: new violation counts by type. Prints one JSON line."""
import json, collections
def cnt(p):
    try:
        d = json.load(open(p))
    except Exception as e:
        return {"error": str(e)}
    return dict(collections.Counter(v["type"] for k in ("violations", "unconnected_items") for v in d.get(k, [])))
a, b = cnt("runs/builder/e321/drc.json"), cnt("runs/builder/e321/drc_base.json")
new = {k: a.get(k, 0) - b.get(k, 0) for k in set(a) | set(b) if a.get(k, 0) != b.get(k, 0)}
print(json.dumps(dict(lanes=a, base=b, new=new)))
