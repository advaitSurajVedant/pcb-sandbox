p = "router/fr_keepout/lane_ribbon.py"
s = open(p).read()
s = s.replace('''        ln["a"] = rank.get(g, 0) * STEP
''', '''        ln["a"] = (rank.get(g, 0) + 1) * STEP  # E279 s2: offset at both ends, rank 0 included
''')
s = s.replace('''        ln["c"] = ln["a"] + max(CLR0, d0) if ln["a"] else d0
        if tok and sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])) > ln["c"] + 3 * d0:
            eps = _trim(pts, ln["c"])''', '''        ln["c"] = ln["a"] + max(CLR0, d0)
        ln["cf"] = ln["c"]  # far end mirrors the start
        if tok and sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])) > ln["c"] + ln["cf"] + 3 * d0:
            eps = _trim(pts, ln["c"])
        elif tok:
            SKIPPED.append(k)''')
s = s.replace('''        ln["eps"] = [(_trim(pts, ln["a"])[0] if ln["a"] else pts[0]), pts[-1], eps[0]]''', '''        ln["eps"] = [_trim(pts, ln["a"])[0], _trim(pts[::-1], ln["a"])[0], eps[0]]''')
s = s.replace('''poly = _cut(_cut(ln["pts"], ln["c"])[::-1], dd)[::-1]''', '''poly = _cut(_cut(ln["pts"], ln["c"])[::-1], ln["cf"])[::-1]''')
s = s.replace('TOKS: dict = {}', 'SKIPPED: list = []  # E279 s2: lanes too short for both offsets\nTOKS: dict = {}', 1)
open(p, "w").write(s)
