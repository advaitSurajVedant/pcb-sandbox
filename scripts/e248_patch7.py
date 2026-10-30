p='router/core/spine.py'
s=open(p).read()
def rep(a,b,cnt=1):
    global s
    assert a in s, a
    s=s.replace(a,b,cnt)
# pre-loop: skip tied pairs
rep("""                    posb = {w_: r_ for r_, w_ in enumerate(ob0)}""","""                    ka_ = [(pa_[0] * (ea[i][1] - ca[1]) - pa_[1] * (ea[i][0] - ca[0])) for i in range(n)]
                    kb_ = [(pb_[0] * (eb[i][1] - cb[1]) - pb_[1] * (eb[i][0] - cb[0])) for i in range(n)]
                    if max(ka_) - min(ka_) < 0.05 or max(kb_) - min(kb_) < 0.05:
                        continue   # pins in a line along the leave direction: order comes from the legs (below)
                    posb = {w_: r_ for r_, w_ in enumerate(ob0)}""")
rep("            if best_[0] < n:\n","            if best_[1] is not None and best_[0] < n:\n")
# post legs: orders from leg ends
rep("""                        legsA, legsB = res_["A"][0], res_["B"][0]
""","""                        legsA, legsB = res_["A"][0], res_["B"][0]
                        if E248:   # lane order = the order in which the legs end across the lane (not the pins' sort, which ties on a column)
                            nA_ = np.array([-pa_dir[1], pa_dir[0]], float)
                            nB_ = np.array([pb_dir[1], -pb_dir[0]], float)
                            oa_ = sorted(range(n), key=lambda i: float(np.dot(np.array(legsA[i][-1][:2]) - np.array(ca), nA_)))
                            ob2_ = sorted(range(n), key=lambda i: float(np.dot(np.array(legsB[i][-1][:2]) - np.array(cb), nB_)))
                            if oa_ != ob2_:
                                why = "leg ends cross between the two ends"
                                continue
""")
rep("""                            bestlen, pts, why, bd_ = L_, q, w_, (""","""                            ord_best = (oa_, ob2_)
                            bestlen, pts, why, bd_ = L_, q, w_, (""")
rep("""            oa = sorted(range(n), key=lambda i: cross(t0, ea[i], ca))
            ob_ = sorted(range(n), key=lambda i: cross(t1, eb[i], cb))
""","""            oa = sorted(range(n), key=lambda i: cross(t0, ea[i], ca))
            ob_ = sorted(range(n), key=lambda i: cross(t1, eb[i], cb))
            if E248:
                oa, ob_ = ord_best
""")
# remove the earlier simple filter (orders from pins) 
rep("""                    if E248 and oa_ != ob2_:
                        continue
""","")
open(p,'w').write(s)
