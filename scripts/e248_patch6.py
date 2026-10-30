p='router/core/spine.py'
s=open(p).read()
a="""                        ta = (res_["A"][1] + 1.2, [res_["A"][3]], res_["A"][2])
                        tb = (res_["B"][1] + 1.2, [res_["B"][3]], res_["B"][2])
"""
b="""                        stA = stB = 1.2
                        if E248:   # E248: the stub from the leg end to the lane start is long enough that neighbouring diagonals keep >= W+CLR apart
                            stA = _stub(legsA, ca, pa_dir, oa_, res_["A"][2], n)
                            stB = _stub(legsB, cb, -np.array(pb_dir), ob2_, res_["B"][2], n)
                        ta = (res_["A"][1] + stA, [res_["A"][3]], res_["A"][2])
                        tb = (res_["B"][1] + stB, [res_["B"][3]], res_["B"][2])
"""
assert a in s
s=s.replace(a,b)
a="def _ends("
b='''def _stub(legs, c, t, order, sh, n):
    """E248: stub length from the leg ends to the lane start: tan(angle) of the sideways move <= 0.29, so neighbours stay >= W+CLR apart"""
    t = np.array(t, float)
    nrm = np.array([-t[1], t[0]])
    lat = 0.0
    for k, i in enumerate(order):
        off = float(np.dot(np.array(legs[i][-1][:2]) - np.array(c), nrm))
        lat = max(lat, abs(off - (sh + (k - (n - 1) / 2) * PITCH)))
    return min(max(1.2, 3.6 * lat + 0.3), 12.0)


def _ends('''
s=s.replace(a,b,1)
open(p,'w').write(s)
