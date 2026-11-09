import sys
src = open('scripts/e483_s1b.py').read().split('placed = []')[0]
exec(compile(src, 'dbg', 'exec'))
import collections
n = KK[0]; h = hops[0]; s0 = nearest_s(poly[n], cum[n], tuple(h['xy'])); print(h['xy'], s0)
c = collections.Counter()
for k in range(0, 121):
    for sg_ in (1, -1):
        s = s0+sg_*0.05*k; q = pt_at(poly[n], cum[n], s)
        if not seg_ok_static(q, q, VIA, n, None): c['static'] += 1; continue
        if any(m == KK[1] and psd(q, a, cc)-VIA/2-W[m]/2 < CS for a, cc, m in origsegs): c['kk1'] += 1; continue
        c['ok'] += 1
print(c)
q = pt_at(poly[n], cum[n], s0)
print(q, [ (nm[p[7]], round(seg_pad(q,q,p,1.0),2)) for p in near_pads(q)][:6], edge_gap(q,q))
print(W, [round(psd(q,a,cc),2) for a,cc,m in origsegs if m==KK[1] and psd(q,a,cc)<3], [round(psd(q,a,cc),2) for a,cc,m in origsegs if m==KK[2] and psd(q,a,cc)<3])
