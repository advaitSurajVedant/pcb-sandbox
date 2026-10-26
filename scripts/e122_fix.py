p = "scripts/e122_gate.py"
s = open(p).read()
s = s.replace('''            if nocand_out is not None and grids_fn is not None and len(nocand_out) < MAXREPLAY:
                nocand_out.append((c, grids_fn()))
            continue''', '''            if nocand_out is not None and grids_fn is not None and len(nocand_out["list"]) < MAXREPLAY:
                nocand_out["list"].append(grids_fn(c))
            elif nocand_out is not None:
                nocand_out["skipped"] = nocand_out.get("skipped", 0) + 1
            continue''')
a = s.index("def replay_nocand")
b = s.index("# ------------------------------------------------------------------ bundles")
s = s[:a] + '''def replay_one(ep, c):
    """Right when c found no candidate: the designer's path through the legality grids -> a rule name, or 'no designer path'."""
    path = designer_path(ep.design_b, c.k, c.a, c.b, None)
    if not path:
        return "no designer path"
    w = max([q[4] for q in path if q[0] == "seg"] or [ep.w])
    return replay(ep, c, path, make_grids(ep, w))


def summarize(nocand):
    out = {"n": len(nocand["list"]) + nocand.get("skipped", 0), "tested": 0, "no_designer_path": 0, "counts": {}}
    for res in nocand["list"]:
        if res == "no designer path":
            out["no_designer_path"] += 1
            continue
        out["tested"] += 1
        out["counts"][res] = out["counts"].get(res, 0) + 1
    return out


''' + s[b:]
old1 = '''        nocand = []
        gf = lambda: make_grids(ep, ep.w)  # noqa: E731
        laid = run_all(ep, ep.conns, deadline=deadline, nocand_out=nocand, grids_fn=gf)
'''
new1 = '''        nocand = {"list": []}
        laid = run_all(ep, ep.conns, deadline=deadline, nocand_out=nocand, grids_fn=lambda c: replay_one(ep, c))
'''
assert old1 in s
s = s.replace(old1, new1)
s = s.replace('r["replay"] = replay_nocand(ep, nocand, "e120")', 'r["replay"] = summarize(nocand)')
s = s.replace('r["replay"] = replay_nocand(ep, nocand, "window")', 'r["replay"] = summarize(nocand)')
s = s.replace('r["bundle_plain_laid"] = len(laid and [1 for c in ep.conns if id(c) in in_b and id(c) in laid])',
              'r["bundle_plain_laid"] = sum(1 for c in ep.conns if id(c) in in_b and id(c) in laid)')
open(p, "w").write(s)
