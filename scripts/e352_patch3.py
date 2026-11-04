import re
f='router/fr_keepout/e340_replay_lay.py'
s=open(f).read()
old="""            j1 = _fan(P, off[0]); j2 = _fan(off[-1], Q)
"""
new="""            j1 = _fan(P, off[0]); j2 = _fan(off[-1], Q)
            if _os.environ.get("E352_TAPER", "1") == "1" and (j1 is None or j2 is None):   # step 3: leave the pin straight at the pin pitch, converge at 45 deg to the offset further along
                def _cut(pl, u):   # point at arc length u from the start of pl, and pl after it
                    acc = 0.0
                    for i_ in range(len(pl) - 1):
                        sl = math.hypot(pl[i_ + 1][0] - pl[i_][0], pl[i_ + 1][1] - pl[i_][1])
                        if acc + sl >= u and sl > 1e-9:
                            f_ = (u - acc) / sl
                            return (pl[i_][0] + f_ * (pl[i_ + 1][0] - pl[i_][0]), pl[i_][1] + f_ * (pl[i_ + 1][1] - pl[i_][1])), [None] + pl[i_ + 1:]
                        acc += sl
                    return None, None
                def _taper(A, pl):
                    d0 = (pl[1][0] - pl[0][0], pl[1][1] - pl[0][1]); nr = math.hypot(*d0) or 1e-9
                    d0 = (d0[0] / nr, d0[1] / nr)
                    for u in (0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0):
                        Bu, rest = _cut(pl, u)
                        if Bu is None:
                            break
                        for s_ in (1.0, 1.5, 2.0, 0.5, 3.0):
                            if s_ > u + 1.0:
                                continue
                            A2 = (A[0] + s_ * d0[0], A[1] + s_ * d0[1])
                            dx, dy = Bu[0] - A2[0], Bu[1] - A2[1]
                            m_ = min(abs(dx), abs(dy))
                            cs = [[A, A2, Bu], [A, A2, (A2[0] + math.copysign(m_, dx), A2[1] + math.copysign(m_, dy)), Bu]]
                            for c_ in cs:
                                if _ok(c_):
                                    return c_, [Bu] + rest[1:]
                    return None, None
                if j1 is None:
                    h_, o2 = _taper(P, off)
                    if h_ is not None:
                        j1, off = h_, o2
                        RS["taper_head"] = RS.get("taper_head", 0) + 1
                if j2 is None and len(off) >= 2:
                    t_, o2 = _taper(Q, off[::-1])
                    if t_ is not None:
                        j2, off = t_[::-1], o2[::-1]
                        RS["taper_tail"] = RS.get("taper_tail", 0) + 1
"""
assert old in s
s=s.replace(old,new,1)
open(f,'w').write(s)
