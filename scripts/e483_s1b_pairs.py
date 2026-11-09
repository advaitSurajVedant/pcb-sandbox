import json, math, sys, collections
p = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'data/trunks-e483b/1efb10c525127ea8.json'))
KK = ['/Clocks & CRTC/KK0', '/Clocks & CRTC/KK1', '/Clocks & CRTC/KK2']
S = [s for s in p['segments'] if s['net'] in KK and s.get('type') == 'fix']


def psd(q, a, c):
    dx, dy = c[0]-a[0], c[1]-a[1]; L = dx*dx+dy*dy
    t = 0 if L == 0 else max(0, min(1, ((q[0]-a[0])*dx+(q[1]-a[1])*dy)/L))
    return math.hypot(q[0]-a[0]-t*dx, q[1]-a[1]-t*dy)


def o(a, b, c): return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])


def ss(a, c, d, e):
    if o(a, c, d)*o(a, c, e) < 0 and o(d, e, a)*o(d, e, c) < 0: return 0
    return min(psd(a, d, e), psd(c, d, e), psd(d, a, c), psd(e, a, c))


rows = []
for i, s in enumerate(S):
    for j in range(i+1, len(S)):
        t = S[j]
        if s['net'] == t['net'] or s['layer'] != t['layer']: continue
        g = ss(s['a'], s['b'], t['a'], t['b'])-(s['w']+t['w'])/2
        if g < 0.2: rows.append((s['net'][-3:], t['net'][-3:], s['layer'], round(s['a'][0]), round(g, 2)))
print(len(rows)); print(collections.Counter((r[0], r[1], r[2]) for r in rows))
print(sorted(set(r[3] for r in rows)))
