p = 'scripts/e472_s1.py'
s = open(p).read()
s = s.replace("    fr, sl, dpd = {}, {}, {}\n", "    fr, sl, dpd, slx = {}, {}, {}, {}\n", 1)
s = s.replace("        dpd[l] = (DP, DS)\n", "        dpd[l] = (DP, DS)\n        slx[l] = (DS > w + CLR + 0.03) & (DV > w / 2 + VD / 2 + CLR + 0.03)\n", 1)
s = s.replace("    return fr, sl, viaok\n", "    return fr, sl, viaok, slx\n", 1)
s = s.replace("    fr, sl, viaok = fields\n", "    fr, sl, viaok, slx = fields\n", 1)
s = s.replace("def funnel_end(bb, e, lay, eg, rank, fr, sl):", "def funnel_end(bb, e, lay, eg, rank, fr, sl, slx):", 1)
s = s.replace('''    for s_ in (0.0, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0):
        P = {i:''', '''    lm = {i: slx[lay] & (dist_mm(pad_edge_mask(lay, {bb["names"][i]})) > w / 2 + CLR) for i in range(n)}      # a lane may touch its own pin's pads
    for s_ in (0.0, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0):
        P = {i:''', 1)
s = s.replace("if not all((s_ == 0 or los(sl[lay], P[i], P2[i])) and los(sl[lay], P2[i], tl[i]) for i in range(n)): continue",
              "if not all((s_ == 0 or los(lm[i], P[i], P2[i])) and los(lm[i], P2[i], tl[i]) for i in range(n)): continue", 1)
s = s.replace('funnel_end(bb, "a", la, ega, ega["rank"], fr, sl)', 'funnel_end(bb, "a", la, ega, ega["rank"], fr, sl, slx)')
s = s.replace('funnel_end(bb, "b", lb, egb, ega["rank"], fr, sl)', 'funnel_end(bb, "b", lb, egb, ega["rank"], fr, sl, slx)')
# drop funnel diag
i = s.index("# ---- funnel diag")
s = s[:i]
s = s.replace("fr_, sl_, via_ = obstacle_fields", "fr_, sl_, via_, _x = obstacle_fields")
open(p, 'w').write(s)
