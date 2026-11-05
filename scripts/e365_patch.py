p = "router/fr_keepout/lane_ribbon_lay.py"
s = open(p).read()
a = "    lanes_out, groups_out = [], []\n    accepted = {}\n"
assert s.count(a) == 1
s = s.replace(a, """    V365 = _E.get("E365_VAR", "")   # E365: seed -> random group subset (50-100% get trunks), order, layer-first per group
    DROP365, FLIPS365 = set(), set()
    if V365 != "":
        import random as _r5
        _rg = _r5.Random(int(V365)); _fr = _rg.uniform(0.5, 1.0)
        order = list(order); _rg.shuffle(order)
        _nk = max(1, round(_fr * len(order)))
        DROP365 = {id(x) for x in order[_nk:]}
        FLIPS365 = {id(x) for x in order if _rg.random() < 0.5}
""" + a)
b = "        LAYS = (pcbnew.B_Cu, pcbnew.F_Cu) if (FLIP_G is not None and g is FLIP_G) else (pcbnew.F_Cu, pcbnew.B_Cu)\n"
assert s.count(b) == 1
s = s.replace(b, """        if id(g) in DROP365:
            groups_out.append(dict(laid=False, why="skip")); continue
""" + b + "        if id(g) in FLIPS365: LAYS = (pcbnew.B_Cu, pcbnew.F_Cu)\n")
open(p, "w").write(s)
print("ok")
