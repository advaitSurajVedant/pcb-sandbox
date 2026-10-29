f='router/core/ribpath.py'
s=open(f).read()
old='''    def sources(c0, e_, r0, r1):
        out = []
        t = r0
        while t <= r1 + 1e-9:
            p = (c0[0] + e_[0] * t, c0[1] + e_[1] * t)
            i, j = field.ix(p[0]), field.iy(p[1])
            if 0 <= i < field.nx and 0 <= j < field.ny and not m[i, j]:
                out.append((t, p, (i, j)))
            t += G
        return out'''
new='''    ms = field.blocked(layer, rad * 0.5, nets, clr, edge_clr)   # the fan near the pins is narrower than the ribbon

    def sources(c0, e_, r0, r1):
        out = []
        t = 0.9
        clear = True
        while t <= r1 + 1e-9:
            p = (c0[0] + e_[0] * t, c0[1] + e_[1] * t)
            i, j = field.ix(p[0]), field.iy(p[1])
            if not (0 <= i < field.nx and 0 <= j < field.ny) or ms[i, j]:
                clear = False
            if not clear:
                break
            if t >= r0 and not m[i, j]:
                out.append((t, p, (i, j)))
            t += G
        return out'''
assert old in s
open(f,'w').write(s.replace(old,new))
