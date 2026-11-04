f='router/fr_keepout/lane_ribbon_lay.py'
s=open(f).read()
a="""            if pi in cache:
                if cache[pi] is not None:
                    out.append(cache[pi])
                continue
            fx0"""
assert a in s
a2="""            if pi in cache:
                if cache[pi] is not None:
                    out.append(cache[pi])
                continue
            dk_ = (layer, round(m, 3), pi)
            if dk_ in _DM:   # step 3: the distance map does not depend on hs: built once per pad, only the footprint dilation is per bundle size
                if _DM[dk_] is None:
                    cache[pi] = None
                    continue
                fy0, fx0, Dm = _DM[dk_]
            else:
                fy0 = fx0 = None
            if fx0 is not None:
                oy, ox = (-fy0) % 5, (-fx0) % 5
                bls = []
                if hs <= 0:
                    bls = [Dm[oy::5, ox::5]] * 4
                else:
                    for o in range(4):
                        fk = (o, round(hs, 3))
                        if fk not in _FOOT:
                            dx, dy = DIRS[o]; nr = math.hypot(dx, dy); px, py = -dy / nr, dx / nr
                            K = int(math.ceil(hs / f_)) + 1
                            ft = np.zeros((2 * K + 1, 2 * K + 1), bool)
                            for t in np.arange(-hs, hs + 1e-9, f_ / 2):
                                ft[K + int(round(t * py / f_)), K + int(round(t * px / f_))] = True
                            _FOOT[fk] = ft
                        bls.append(binary_dilation(Dm, structure=_FOOT[fk])[oy::5, ox::5])
                cache[pi] = (p.GetNetCode(), (fy0 + oy) // 5, (fx0 + ox) // 5, bls)
                out.append(cache[pi])
                continue
            fx0"""
s=s.replace(a,a2,1)
b="""            if fx1 < fx0 or fy1 < fy0:
                cache[pi] = None
                continue"""
assert b in s
s=s.replace(b,"""            if fx1 < fx0 or fy1 < fy0:
                cache[pi] = None
                _DM[(layer, round(m, 3), pi)] = None
                continue""",1)
c="""            Dm = (_poly_dist(_padpoly(p, layer), pts).reshape(ii.shape) < m)
"""
assert c in s
s=s.replace(c,c+"            _DM[(layer, round(m, 3), pi)] = (fy0, fx0, Dm)\n",1)
s=s.replace("    _PB = {}\n","    _PB = {}\n    _DM = {}\n",1)
open(f,'w').write(s)
