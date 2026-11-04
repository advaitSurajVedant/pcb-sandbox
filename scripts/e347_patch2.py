p = "router/fr_keepout/e340_replay_lay.py"
s = open(p).read()
s = s.replace("    def search_leg(a, b, L, skip):", "    def search_leg(a, b, L, skip, gpts=None):", 1)
s = s.replace("        cand = C.search(ob, Ww, (ia[0] - i0, ia[1] - j0), (ib[0] - i0, ib[1] - j0), 0.5, fr, lab)",
"""        gm = None
        if gpts:
            gm = np.zeros(ob.shape, bool)
            for (x1, y1), (x2, y2) in zip(gpts, gpts[1:]):
                m = max(2, int(math.hypot(x2 - x1, y2 - y1) / (G / 2)))
                for q in range(m + 1):
                    i, j = C.ridx(x1 + (x2 - x1) * q / m, y1 + (y2 - y1) * q / m)
                    if i0 <= i < i1 and j0 <= j < j1:
                        gm[i - i0, j - j0] = True
            gm = binary_dilation(gm, iterations=max(1, int(round(0.3 / G))))
        cand = C.search(ob, Ww, (ia[0] - i0, ia[1] - j0), (ib[0] - i0, ib[1] - j0), 0.5, fr, lab, gm)""", 1)
s = s.replace("""        if arm == "F":
            new = []""", """        if arm == "S":   # E347: our own search leg by leg between the designer's via spots on the designer's layers; guide per E347_GUIDE
            gmode = _os.environ.get("E347_GUIDE", "none")
            wps = [P] + [tuple(v) for v in vs] + [Q]
            new = []
            for li, (dpts, L) in enumerate(pieces):
                a, b = wps[li], wps[li + 1]
                gp_ = None
                if gmode == "designer":
                    gp_ = dpts
                elif gmode == "line":
                    gp_ = [a, b]
                    def hits(seg):
                        for u_, v_ in zip(seg, seg[1:]):
                            for t in range(21):
                                x_ = u_[0] + (v_[0] - u_[0]) * t / 20
                                y_ = u_[1] + (v_[1] - u_[1]) * t / 20
                                if any(nc_ != p.GetNetCode() and l_ < x_ < r_ and t_ < y_ < b_ for (l_, r_, t_, b_, nc_) in pad_boxes):
                                    return True
                        return False
                    if hits([a, b]):
                        for c_ in ((a[0], b[1]), (b[0], a[1])):
                            if not hits([a, c_, b]):
                                gp_ = [a, c_, b]; break
                if math.hypot(a[0] - b[0], a[1] - b[1]) <= 2 * G:
                    leg = [a, b]
                else:
                    leg = search_leg(a, b, L, skip, gp_)
                if leg is None:
                    break
                new.append((leg, L))
            if len(new) < len(pieces):
                fail("S_nosearch"); continue
            pieces = new
        if arm == "F":
            new = []""", 1)
open(p, "w").write(s)
p = "router/e346_run.py"
s = open(p).read()
s = s.replace("if __name__", """for _a, _g in (("SP", "none"), ("CP", "designer"), ("LP", "line")):
    m.ARMS[_a] = dict(m.ARMS["P2"], E340_ARM="S", E347_GUIDE=_g)
if __name__""", 1)
open(p, "w").write(s)
