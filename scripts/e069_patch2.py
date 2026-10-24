p = "router/bundle_finish/finish.py"
s = open(p).read()
s = s.replace("""            r = m.solve(net, A[:2], Bq[:2], 1500000, A[2], Bq[2])
            if r["reach"] in ("walled", "capped"):""", """            r = m.solve(net, A[:2], Bq[:2], 1500000, A[2], Bq[2])
            if window and r["reach"] in ("walled", "capped") and grow[0] < 8.0:   # grow the window once
                grow[0] = 8.0
                m = Model(work, SCALE, CMIN, W(ia, ib))
                A, Bq = _ends(m.b, ia, ib)
                r = m.solve(net, A[:2], Bq[:2], 1500000, A[2], Bq[2])
            if r["reach"] in ("walled", "capped"):""", 1)
s = s.replace("""    for net, ia, ib in opens(base):
        if time""", """    for net, ia, ib in opens(base):
        grow[0] = 3.0
        if time""", 1)
open(p, "w").write(s)
