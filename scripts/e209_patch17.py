f='router/core/ribpath.py'
s=open(f).read()
old='''    # collapse collinear points'''
new='''    # string pulling on the full-width mask: drop vertices while the straight line stays free
    def free_line(a, b):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        k = max(int(L / (G * 0.5)), 1)
        for q in range(k + 1):
            x = a[0] + (b[0] - a[0]) * q / k
            y = a[1] + (b[1] - a[1]) * q / k
            i, j = field.ix(x), field.iy(y)
            if not (0 <= i < nx and 0 <= j < ny) or m[i, j]:
                return False
        return True
    pulled = [path[0]]
    k = 0
    while k < len(path) - 1:
        nxt = k + 1
        for q in range(len(path) - 1, k, -1):
            if free_line(path[k], path[q]):
                nxt = q
                break
        pulled.append(path[nxt])
        k = nxt
    path = pulled
    # collapse collinear points'''
assert old in s
open(f,'w').write(s.replace(old,new,1))
