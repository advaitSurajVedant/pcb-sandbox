p='router/core/ribleg.py'
s=open(p).read()
s=s.replace("H = 0.1\n","H = 0.1\nWHY = [\"\"]\n")
s=s.replace("    best = {}\n    heap = []","    WHY[0] = \"no path\"\n    best = {}\n    heap = []")
s=s.replace("""        if pops > 150000:
            return None""","""        if pops > 150000:
            WHY[0] = "pops"
            return None""")
s=s.replace("""    if nx * ny > 900000:
        return None""","""    if nx * ny > 900000:
        WHY[0] = "big"
        return None""")
open(p,'w').write(s)
p='router/core/ribbons.py'
s=open(p).read()
s=s.replace("from ribleg import leg  # noqa: E402","from ribleg import leg, WHY  # noqa: E402")
s=s.replace("""                    rep.setdefault("leg_none", 0)""","""                    rep.setdefault("leg_why", []).append([i, "A" if la_ is None else "B", WHY[0], [round(v, 2) for v in (path[0][0] if la_ is None else mid[-1][0])], [round(v, 2) for v in (mid[0][0] if la_ is None else path[-1][0])]])
                    rep.setdefault("leg_none", 0)""")
open(p,'w').write(s)
