import re
p = "router/finish/grouped_vias.py"
s = open(p).read()
s = s.replace('''    todo = [d for d in res["list"] if d["class"] == "via"]''',
'''    todo = [d for d in res["list"] if d["class"] in (("via", "free") if arm == "path" else ("via",))]''')
s = s.replace('''        if arm == "grouped":
            _grouped(''', '''        if arm == "path":
            _path(F, cs, sp, b, added_tracks, added_vias, deadline, log)
        elif arm == "grouped":
            _grouped(''')
s = s.replace('''    stats["vias_added"] = len(added_vias)
''', '''    stats["vias_added"] = len(added_vias)
    stats["how"] = {}
    for c in conns:
        key = "%s:%s" % (c.d["class"], c.how or ("failed: " + (c.reason or "?")))
        stats["how"][key] = stats["how"].get(key, 0) + 1
''', 1)
s = s.replace('''        self.reason = ""
''', '''        self.reason = ""
        self.how = ""
''', 1)
s = s.replace('''def _alone(''', '''def _path(F, cs, sp, b, added_tracks, added_vias, deadline, log):
    """E085: per open, a one-layer path first (any layer both pads share), else one via with two halves (spots alone)."""
    cs.sort(key=lambda c: c.len)
    for c in cs:
        if time.time() > deadline:
            c.reason = "budget"
            continue
        common = [L for L in c.la if L in c.lb]
        for L in common:
            r = F.route(c.k, L, c.a, c.b, margin=max(9.0, _band(c)))
            if r:
                c.pieces, c.vias, c.how = [(L, r)], [], "one-layer"
                break
        if not c.pieces:
            _solve(F, c, sp, [], deadline)
            if c.pieces:
                c.how = "via"
            else:
                c.reason = ("no one-layer path, " if common else "no shared layer, ") + "no via route"
        if c.pieces:
            _commit(F, c, b, added_tracks, added_vias)


def _alone(''', 1)
open(p, "w").write(s)

r = open("scripts/e083_run.py").read()
r = r.replace("e083", "e085").replace('"via_opens_closed": stats["closed"]', '"via_opens_closed": stats["closed"], "how": stats.get("how")')
r = r.replace('budget = float(sys.argv[4]) if len(sys.argv) > 4 else 400.0', 'budget = float(sys.argv[4]) if len(sys.argv) > 4 else 120.0')
open("scripts/e085_run.py", "w").write(r)
