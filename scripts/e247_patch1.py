"""E247: patch guided.py (LITERAL flag, fail reasons) and e237_trace.py (modes literal, literal_alone). Run once."""
p = "router/core/guided.py"
s = open(p).read()
s = s.replace("""            dnew, dok = [], bool(dlegs)
""", """            dnew, dok, dwhy = [], bool(dlegs), ("nolegs" if not dlegs else "")
""", 1)
s = s.replace("""                if wn_:
                    dok = False
""", """                if wn_:
                    dok = False
                    dwhy = "%s@%s" % (wn_, ly)
""", 1)
s = s.replace("""                    if not via_ok(c, S.v(*vp), base + accepted + dnew, pa[i].GetNetCode()):
                        dok = False
                        break""", """                    if not via_ok(c, S.v(*vp), base + accepted + dnew, pa[i].GetNetCode()):
                        dok = False
                        dwhy = "via"
                        break""", 1)
s = s.replace("""                rep["fails"].append([i, "direct"])""", """                rep["fails"].append([i, "direct", dwhy] if LITERAL else [i, "direct"])""", 1)
s = s.replace("""DIRECT_ONLY = False
""", """DIRECT_ONLY = False
LITERAL = os.environ.get("PCB_E247_LITERAL") == "1"   # E247: lay the planned lanes exactly, no search; fails say what they hit
""", 1)
open(p, "w").write(s)
p = "router/e237_trace.py"
s = open(p).read()
s = s.replace("""        if mode == "alone":
            w, v, r = G.lay_bundle(c, ob, bd, [], [], [], grid, prm)""", """        if mode in ("literal", "literal_alone"):   # E247: planned lanes exactly, no search
            G.DIRECT_ONLY, G.DIRECT = True, True
            store_bd.append(bd["nets"][0])
            if mode == "literal_alone":
                w, v, r = G.lay_bundle(c, ob, bd, [], [], [], grid, prm)
            else:
                w, v, r = G.lay_bundle(c, ob, bd, accepted, acc, vias_all, grid, prm)
            fb = None
        elif mode == "alone":
            w, v, r = G.lay_bundle(c, ob, bd, [], [], [], grid, prm)""", 1)
open(p, "w").write(s)
