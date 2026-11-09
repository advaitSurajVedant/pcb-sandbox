import runpy, collections, math, sys
g = runpy.run_path('scripts/e483_s1b.py', run_name='s1b')
net_v, KK, LAY, W, CS, VIA, VIAS = g['net_v'], g['KK'], g['LAY'], g['W'], g['CS'], g['VIA'], g['VIAS']
ss, psd, seg_ok_static = g['ss'], g['psd'], g['seg_ok_static']
c = collections.Counter(); bylay = collections.Counter()
for n in KK:
    for i in range(1, len(net_v[n])):
        a = tuple(net_v[n][i-1][:2]); b = tuple(net_v[n][i][:2]); l = LAY[n][i-1]; w = W[n]
        why = set()
        if not seg_ok_static(a, b, w, n, l): why.add('static')
        for m in KK:
            if m == n: continue
            for j in range(1, len(net_v[m])):
                if LAY[m][j-1] == l and ss(a, b, tuple(net_v[m][j-1][:2]), tuple(net_v[m][j][:2]))-(w+W[m])/2 < CS: why.add('wire:'+m[-3:])
        for x, y, m in VIAS:
            if m != n and psd((x, y), a, b)-VIA/2-w/2 < CS: why.add('via')
        if why: c[tuple(sorted(why))] += 1
print(c.most_common(8))
print(collections.Counter(LAY[n][i] for n in KK for i in range(len(LAY[n]))))
