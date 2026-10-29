f='router/core/ribpath.py'
s=open(f).read()
old='''    while k < len(path) - 1:
        nxt = k + 1
        for q in range(len(path) - 1, k, -1):
            if free_line(path[k], path[q]):
                nxt = q
                break'''
new='''    pdir = (sd0[0], sd0[1])
    while k < len(path) - 1:
        nxt = k + 1
        for q in range(len(path) - 1, k, -1):
            vx, vy = path[q][0] - path[k][0], path[q][1] - path[k][1]
            L = math.hypot(vx, vy)
            if q > k + 1 and L > 1e-9 and (vx * pdir[0] + vy * pdir[1]) / L < 0.3:   # a turn of more than ~70 degrees
                continue
            if free_line(path[k], path[q]):
                nxt = q
                break
        vx, vy = path[nxt][0] - path[k][0], path[nxt][1] - path[k][1]
        L = math.hypot(vx, vy) or 1.0
        pdir = (vx / L, vy / L)'''
assert old in s
s=s.replace(old,new,1)
s=s.replace('''    pulled = [path[0]]''','''    pulled = [path[0]]
    sd0 = [x[3] for x in srcs if x[2] == (round((path[0][0] - field.x0) / G), round((path[0][1] - field.y0) / G))][0]''',1)
open(f,'w').write(s)
