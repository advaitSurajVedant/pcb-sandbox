p = 'router/fr_keepout/lanes.py'
s = open(p).read()
a = s.index("    jog = 0.5 * h\n    sq = sum(")
b = s.index("    return pre + [pin, pout] + post, (pre[-1], pin, pout, post[0])\n") + len("    return pre + [pin, pout] + post, (pre[-1], pin, pout, post[0])\n")
new = '''    sqs = ls(q)
    qlat = lt(q)
    jog = max(0.5 * h, abs(t0 - qlat))   # jog at most 45 degrees
    rects = [rc for pi_, (rc, ly) in enumerate(ck.pads)
             if (not ly or layer in ly) and not (pn and net is not None and pi_ < len(pn) and pn[pi_] == net)]

    def at(sv, lat):
        return (ux * sv + nx * lat, uy * sv + ny * lat)

    def jog_ok(sa, sb):   # jog from (sa, qlat) to (sb, t0)
        pa, pb = at(sa, qlat), at(sb, t0)
        return all(seg_rect(pa, pb, rc) >= r for rc in rects)

    sin = s0
    for _ in range(40):
        if jog_ok(sin - jog, sin):
            break
        sin -= 0.2
    sout = s1
    for _ in range(40):
        if jog_ok(sout + jog, sout):
            break
        sout += 0.2
    pin, pout = at(sin, t0), at(sout, t0)
    cin, cout = at(sin - jog, qlat), at(sout + jog, qlat)
    pre = [pt for k, pt in enumerate(poly) if k <= i and ls(pt) < ls(cin) - 1e-6]
    post = [pt for k, pt in enumerate(poly) if k > i and ls(pt) > ls(cout) + 1e-6]
    if not pre or not post:
        return None, None
    return pre + [cin, pin, pout, cout] + post, (cin, pin, pout, cout)
'''
s = s[:a] + new + s[b:]
open(p, 'w').write(s)
