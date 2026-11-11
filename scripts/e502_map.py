import json, math
R = 'runs/builder/e492/plans/'
P = json.load(open(R + 'P/1efb10c525127ea8.json'))
O = json.load(open(R + 'O/1efb10c525127ea8.json'))
out = {}
for k in range(3):
    n = '/Clocks & CRTC/KK%d' % k
    ps = [s for s in P['segments'] if s['net'] == n]
    os_ = [s for s in O['segments'] if s['net'] == n]
    pv = [v for v in P['vias'] if v['net'] == n]
    L = lambda s: math.dist(s['a'], s['b'])
    def pd(p, a, b):
        dx, dy = b[0]-a[0], b[1]-a[1]
        l = dx*dx+dy*dy
        t = 0 if l == 0 else max(0, min(1, ((p[0]-a[0])*dx+(p[1]-a[1])*dy)/l))
        return math.hypot(p[0]-a[0]-t*dx, p[1]-a[1]-t*dy)
    res = {}
    for tol in (0.5, 1, 2, 4, 8):
        m = 0
        for s in os_:
            mid = ((s['a'][0]+s['b'][0])/2, (s['a'][1]+s['b'][1])/2)
            if min(pd(mid, q['a'], q['b']) for q in ps) <= tol:
                m += L(s)
        res[tol] = round(m, 1)
    tot = round(sum(L(s) for s in os_), 1)
    pF = round(sum(L(s) for s in ps if s['layer'] == 'F.Cu'), 1)
    pB = round(sum(L(s) for s in ps if s['layer'] == 'B.Cu'), 1)
    out[n] = dict(O_mm=tot, P_F=pF, P_B=pB, P_vias=len(pv), mapped_by_tol=res)
    print(n, out[n])
json.dump(out, open('runs/builder/e502/map.json', 'w'), indent=1)
