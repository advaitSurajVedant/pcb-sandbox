p = "router/fr_keepout/lane_ribbon_lay.py"
s = open(p).read()
a = "    if EXACT:\n        width = width - G\n    h = int(width / 2 / G) + 1\n    e = np.zeros"
assert a in s
s = s.replace(a, "    h = int(width / 2 / G) + (0 if EXACT else 1)\n    e = np.zeros")
a = "            i0, j0 = ridx(tomm(b.GetLeft()) - clr, tomm(b.GetTop()) - clr); i1, j1 = ridx(tomm(b.GetRight()) + clr, tomm(b.GetBottom()) + clr)\n"
assert a in s
s = s.replace(a, a + "            if EXACT:   # cells whose centre lies inside the pad box\n                i0, j0 = int(math.ceil((tomm(b.GetTop()) - Y0) / G)), int(math.ceil((tomm(b.GetLeft()) - X0) / G))\n                i1, j1 = int(math.floor((tomm(b.GetBottom()) - Y0) / G)), int(math.floor((tomm(b.GetRight()) - X0) / G))\n")
open(p, "w").write(s)
