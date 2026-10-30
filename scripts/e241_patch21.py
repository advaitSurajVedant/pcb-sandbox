p = "router/core/spine.py"
s = open(p).read()


def rep(old, new):
    global s
    assert s.count(old) == 1, old
    s = s.replace(old, new)


rep("def de_legs(ws, nm, es, c, o, order, lays):", "def de_legs(ws, nm, es, c, o, order, lays, LeX):")
rep("    for Le in DE_LE:\n        legs, cross, lay", "    for Le in (LeX,):\n        legs, cross, lay")
rep("            for pa_dir in cand_a:\n                for pb_dir in cand_b:\n",
    "            LES_ = DE_LE if MODE == 'DE' else (None,)\n"
    "            for pa_dir, LeA_ in [(d_, L_) for d_ in cand_a for L_ in LES_]:\n"
    "                for pb_dir, LeB_ in [(d_, L_) for d_ in cand_b for L_ in LES_]:\n")
rep("ck_ = (nm_, tuple(o_), tuple(ord_))", "ck_ = (nm_, tuple(o_), tuple(ord_), LeA_ if nm_ == 'A' else LeB_)")
rep("got = de_legs(ws, nm_, es_, c_, o_, ord_, lays_)", "got = de_legs(ws, nm_, es_, c_, o_, ord_, lays_, ck_[3])")
open(p, "w").write(s)
