s = open("scripts/_e472_mk2.py").read()
a = '''    resv.update({gk_: groups[gk_]["rect"][SIDE[gk_]] for gk_ in GK})'''
b = a + '''
    for gk_ in GK:
        g_ = groups[gk_]
        g_["F"] = {lay: group_F(g_["pins"], g_["pcs"], g_["ax"], SIDE[gk_], lay, g_["nl"]) for lay in (BL, FL)}
        g_["Fmax"] = max(g_["F"].values())
        for lay in (BL, FL): gF[(gk_, lay)] = g_["F"][lay]'''
assert a in s
open("scripts/_e472_mk2.py", "w").write(s.replace(a, b, 1))
