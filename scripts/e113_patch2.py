p='router/bundle_core/draw.py'
s=open(p).read()
old="                why[r] = why.get(r, 0) + 1\n"
new=old+"                _trace(c, r)\n"
assert s.count(old)==1
s=s.replace(old,new)
s=s.replace("def draw(d,",'''def _trace(c, reason):
    """E113: one JSON line per connection the direct pass could not lay (only when PCB_CORE_TRACE names a file)."""
    f = os.environ.get("PCB_CORE_TRACE")
    if f:
        import json
        with open(f, "a") as fh:
            fh.write(json.dumps({"conn": c["id"], "net": c["net"], "reason": reason, "nodes": stubs.LAST_N[0]}) + "\\n")


def draw(d,''',1)
open(p,'w').write(s)
