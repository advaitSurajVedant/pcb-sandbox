p='router/fr_keepout/lane_ribbon_lay.py'
s=open(p).read()
a="""    lanes_out, groups_out = [], []
    accepted = {}
"""
b="""    _E = __import__("os").environ
    FLIP_G = None
    if _E.get("E335_FLIP", "") != "":   # E335: the k-th largest group tries the other layer first
        _k = int(_E["E335_FLIP"]); FLIP_G = order[_k] if _k < len(order) else None
    if _E.get("E335_SEED", "") != "":   # E335: shuffled group order
        import random as _r
        order = list(order); _r.Random(int(_E["E335_SEED"])).shuffle(order)
    lanes_out, groups_out = [], []
    accepted = {}
"""
assert a in s; s=s.replace(a,b,1)
a="    for g in order:\n        print('group start"
assert a in s
s=s.replace(a,"    for g in order:\n        LAYS = (pcbnew.B_Cu, pcbnew.F_Cu) if (FLIP_G is not None and g is FLIP_G) else (pcbnew.F_Cu, pcbnew.B_Cu)\n        print('group start",1)
assert s.count("for layer in (pcbnew.F_Cu, pcbnew.B_Cu):")==2
s=s.replace("for layer in (pcbnew.F_Cu, pcbnew.B_Cu):","for layer in LAYS:")
open(p,'w').write(s)
