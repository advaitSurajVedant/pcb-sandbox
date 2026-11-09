import json
g = json.load(open('runs/builder/e476/gap.json')); T = g.pop('_total')
L = ['# E476 read: count-once bus gap, v64 run 3 (c3 s0). Script scripts/e476_gap.py, data runs/builder/e476/gap.json',
     'Plan artifact: data/trunks/*.json (6 boards: Aleste, karabas-nano, P8000, tiny-8088, Control_20Board, srambo); planned = both nets of the pair in the plan.',
     'Unit: each adjacent net pair of a bundle once, assigned to the bundle where the designer keeps most; gap = max(des-ours,0) per pair.', '',
     '| board | designer mm | ours mm | gap mm | planned gap mm (%) |', '|---|---|---|---|---|']
bs = sorted(g.items(), key=lambda kv: -kv[1]['gap'])
for n, v in bs[:15]:
    L.append('| %s | %.0f | %.0f | %.0f | %.0f (%d%%) |' % (n[8:], v['des'], v['ours'], v['gap'], v['pl'], 100 * v['pl'] / max(v['gap'], 1)))
L += ['', 'TOTAL all %d boards: designer %.0f, ours %.0f, gap %.0f, on planned nets %.0f (%d%%)' % (len(g), T['des'], T['ours'], T['gap'], T['pl'], 100 * T['pl'] / T['gap']), '', 'Top 3 bundles by gap (top 8 boards):']
for n, v in bs[:8]:
    L.append('- ' + n[8:])
    for r in v['rows'][:3]:
        L.append('  - %s-%s: des %.0f / ours %.0f, gap %.0f (planned %.0f), %d nets: %s' % (r['a'], r['b'], r['des'], r['ours'], r['gap'], r['pl'], len(r['nets']), ','.join(r['nets'][:4])))
k = [v for n, v in g.items() if 'karabas' in n][0]
L += ['', 'karabas-nano rows (D013):']
for r in k['rows']:
    if {r['a'], r['b']} in ({'J5', 'RN5'}, {'RN5', 'U6'}, {'J6', 'U2'}):
        L.append('  - %s-%s: des %.0f / ours %.0f gap %.0f planned %.0f' % (r['a'], r['b'], r['des'], r['ours'], r['gap'], r['pl']))
L.append('  karabas total: des %.0f ours %.0f gap %.0f planned %.0f' % (k['des'], k['ours'], k['gap'], k['pl']))
open('runs/builder/e476/read.md', 'w').write('\n'.join(L) + '\n')
print('\n'.join(L[6:]))
