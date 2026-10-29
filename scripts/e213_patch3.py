p='router/core/guided.py'
s=open(p).read()
s=s.replace("        mw = [mw[0] | out_c, mw[1] | out_c]\n","        mw_full = [mw[0].copy(), mw[1].copy()]\n        mw = [mw[0] | out_c, mw[1] | out_c]\n",1)
s=s.replace("""        if path is None:
            # what walls it""","""        if path is None and prm.get("wide", 1):   # the corridor may be what walls it: search the whole window
            for li in (0, 1):
                for cc in (s, g):
                    mw_full[li][cc[0], cc[1]] = False
            mwb = [bytes(mw_full[0].ravel()), bytes(mw_full[1].ravel())]
            path, why = astar(mwb, bytes(mvia.ravel()), lane, s, g, slay, glay, nx, ny, prm["b"], prm["v"], prm["k"])
            if path is not None:
                rep["wide"] = rep.get("wide", 0) + 1
        if path is None:
            # what walls it""",1)
open(p,'w').write(s)
