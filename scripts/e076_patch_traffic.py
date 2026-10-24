p = "router/plan/traffic.py"
s = open(p).read()
s = s.replace("""        pad = 12
        while True:""", """        pen = ch.get("pen")  # E076 corridor prior (default off): extra cost of entering a tile, L: 2N (layer-major), V: N
        pL, pV = (pen["L"], pen["V"]) if pen else (None, None)
        pad = 12
        while True:""", 1)
s = s.replace("""                for n2, c, ed in nb:
                    g2 = gc + c
""", """                for n2, c, ed in nb:
                    g2 = gc + c
                    if pL is not None:
                        g2 += pV[r] if ed[0] == "V" else pL[n2]
""", 1)
s = s.replace("def plan(m, budget_s=60.0, max_rounds=1000, capfn=None):", "def plan(m, budget_s=60.0, max_rounds=1000, capfn=None, prior=None):", 1)
s = s.replace("""    pin_access(m, g)
    P = Plan(g)""", """    pin_access(m, g)
    if prior is not None:  # E076 hook (default off): prior(m, g, chunks) -> per chunk None or dict(L=, V=) tile costs
        for ch, pn in zip(chunks, prior(m, g, chunks)):
            ch["pen"] = pn
    P = Plan(g)""", 1)
open(p, "w").write(s)
