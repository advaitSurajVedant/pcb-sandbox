p = "router/fr_keepout/lane_ribbon.py"
s = open(p).read()
s = s.replace('''TOKS: dict = {}''', '''STEP = float(os.environ.get("E279_STEP", "1.5"))  # E279: start stand-in k of a group sits k*STEP mm along its lane
CLR0 = float(os.environ.get("E279_CLR", "1.5"))  # E279: fixed lane copper starts this far past the start stand-in
TOKS: dict = {}''', 1)
s = s.replace('''    good, new_nets, wires = [], [], ""
    for k, ln in enumerate(lanes):''', '''    good, new_nets, wires = [], [], ""
    rank: dict = {}
    for k, ln in enumerate(lanes):
        g = ln.get("group")
        ln["a"] = rank.get(g, 0) * STEP
        rank[g] = rank.get(g, 0) + 1''', 1)
s = s.replace('''        if tok and sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])) > 3 * (ln["w"] + ln["clr"] + GAPX):
            eps = _trim(pts, ln["w"] + ln["clr"] + GAPX)''', '''        d0 = ln["w"] + ln["clr"] + GAPX
        ln["c"] = ln["a"] + max(CLR0, d0) if ln["a"] else d0
        if tok and sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])) > ln["c"] + 3 * d0:
            eps = _trim(pts, ln["c"])''', 1)
s = s.replace('''ln["eps"] = [pts[0], pts[-1], eps[0]]''', '''ln["eps"] = [(_trim(pts, ln["a"])[0] if ln["a"] else pts[0]), pts[-1], eps[0]]''', 1)
s = s.replace('''poly = _cut(_cut(ln["pts"], dd)[::-1], dd)[::-1]''', '''poly = _cut(_cut(ln["pts"], ln["c"])[::-1], dd)[::-1]''', 1)
open(p, "w").write(s)
r = open("scripts/e278_run.py").read().replace("runs/builder/e278/c", "runs/builder/e279/c")
r = r.replace('''    env["E278_GAPX"] = "1.0"''', '''    env["E278_GAPX"] = "1.0"''')
open("scripts/e279_run.py", "w").write(r)
