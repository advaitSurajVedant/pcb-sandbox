f='router/core/ribpath.py'
s=open(f).read()
old_a=s.index('    def sources(c0, e_, r0, r1):')
old_b=s.index('    tmap = {s[2]: s for s in tgts}')
new='''    def sources1(c0, e_, r0, r1):
        out = []
        t = 0.9
        while t <= r1 + 1e-9:
            p = (c0[0] + e_[0] * t, c0[1] + e_[1] * t)
            i, j = field.ix(p[0]), field.iy(p[1])
            if not (0 <= i < field.nx and 0 <= j < field.ny) or ms[i, j]:
                break
            if t >= r0 and not m[i, j]:
                out.append((t, p, (i, j), e_))
            t += G
        return out

    def sources(c0, e_, r0, r1):
        both = sources1(c0, e_, r0, r1) + sources1(c0, (-e_[0], -e_[1]), r0, r1)
        return both
    srcs, tgts = sources(start, tip_dir_a, reach0, reach1), sources(end, tip_dir_b, reach0b, reach1b)
    if not srcs or not tgts:
        return None
'''
s=s[:old_a]+new+s[old_b:]
s=s.replace('tmap = {s[2]: s for s in tgts}','tmap = {s[2]: s for s in tgts}')
s=s.replace('''    for t, p, (i, j) in srcs:
        # arrive going away from the row: direction = nearest of the 8 to tip_dir_a
        d0 = max(range(8), key=lambda k: DIRS[k][0] * tip_dir_a[0] + DIRS[k][1] * tip_dir_a[1])''','''    for t, p, (i, j), sd in srcs:
        d0 = max(range(8), key=lambda k: DIRS[k][0] * sd[0] + DIRS[k][1] * sd[1])''')
s=s.replace('sm = {x[2]: x[1] for x in srcs}','sm = {x[2]: x[1] for x in srcs}')
open(f,'w').write(s)
