import json, math, sys
sys.argv = sys.argv[:1]
KK = ['/Clocks & CRTC/KK%d' % k for k in range(3)]
pl = json.load(open('runs/builder/e492/plans/P/1efb10c525127ea8.json'))
S = [s for s in pl['segments'] if s['net'] in KK]


def pd(p, a, c):
    dx, dy = c[0] - a[0], c[1] - a[1]
    l = dx * dx + dy * dy
    t = 0 if l == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / l))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def sd(a, c, d, e):
    def X(p, q, r, s_):
        o = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        return o(p, q, r) * o(p, q, s_) < 0 and o(r, s_, p) * o(r, s_, q) < 0
    if X(a, c, d, e):
        return 0
    return min(pd(a, d, e), pd(c, d, e), pd(d, a, c), pd(e, a, c))


n = 0
pairs = {}
for i, s in enumerate(S):
    for t in S[i + 1:]:
        if s['net'] != t['net'] and sd(s['a'], s['b'], t['a'], t['b']) < (s['w'] + t['w']) / 2 + 0.2 - 1e-3:
            pairs[(s['net'][-3:], t['net'][-3:], s['layer'], t['layer'])] = pairs.get((s['net'][-3:], t['net'][-3:], s['layer'], t['layer']), 0) + 1
print('flattened KK-KK clashes (any layer pair; same-layer pairs matter in P-F/P-B):', pairs)
print('all-pairs total', sum(pairs.values()), 'same-layer in original P', sum(v for k, v in pairs.items() if k[2] == k[3]))
