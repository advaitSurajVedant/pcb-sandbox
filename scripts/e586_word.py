import json
import numpy as np
from scipy.stats import spearmanr
R = 'runs/e586/'
d = json.load(open(R + 'raw.json'))
res, exg, bob = d['res'], d['exg'], d['bobc']
names = list(res)
gap = [res[b]['gap'] for b in names]
dx = [res[b]['ours']['per_conn'] - res[b]['des']['per_conn'] for b in names]
dxa = [res[b]['ours']['cross'] - res[b]['des']['cross'] for b in names]
dh = [(res[b]['ours']['hpwl'] - res[b]['des']['hpwl']) / res[b]['des']['hpwl'] for b in names]
r1 = spearmanr(dx, gap)[0]
r1a = spearmanr(dxa, gap)[0]
rh = spearmanr(dh, gap)[0]
med = float(np.median(dx))


def side(key, want_above):
    for b in names:
        if b.startswith(key):
            return (dx[names.index(b)] > med) == want_above, round(dx[names.index(b)], 4)
    return None, None


chk = dict()
for k, w in [('bobc', 1), ('OpenHardwareExG', 1), ('kitspace_120', 1), ('LED', 0), ('clock_cb2', 0), ('newer-motor', 0)]:
    chk[k] = side(k, w)
t1 = r1 >= 0.6 and all(v[0] for v in chk.values())
ks = list(exg)
ox = [exg[k]['opens'] for k in ks]
r2 = spearmanr([exg[k]['cross'] for k in ks], ox)[0]
r2h = spearmanr([exg[k]['hpwl'] for k in ks], ox)[0]
t2 = r2 >= 0.8
t3 = rh < 0.4 or (r1 - rh) >= 0.2
word = 'CROSSINGS-PREDICT' if (t1 and t2 and t3) else 'NO-PREDICT'
L = ['| board | opens ours | opens des | gap | cross ours | cross des | per-conn ours | per-conn des | hpwl ours | hpwl des |', '|---|---|---|---|---|---|---|---|---|---|']
for b in names:
    r = res[b]
    L.append('| %s | %d | %d | %d | %d | %d | %.3f | %.3f | %.0f | %.0f |' % (b[:30], r['opens_o'], r['opens_d'], r['gap'], r['ours']['cross'], r['des']['cross'], r['ours']['per_conn'], r['des']['per_conn'], r['ours']['hpwl'], r['des']['hpwl']))
L += ['', 'ExG own layouts', '| layout | opens | cross | per-conn | hpwl |', '|---|---|---|---|---|']
for k in ks:
    e = exg[k]
    L.append('| %s | %d | %d | %.3f | %.0f |' % (k, e['opens'], e['cross'], e['per_conn'], e['hpwl']))
L += ['', 'bobc', '| layout | opens | cross | per-conn | hpwl |', '|---|---|---|---|---|']
for k, e in bob.items():
    L.append('| %s | %d | %d | %.3f | %.0f |' % (k, e['opens'], e['cross'], e['per_conn'], e['hpwl']))
open(R + 'table.md', 'w').write('\n'.join(L))
W = ['# E586 word: %s (informational)' % word, '',
     'Cost used: placer cost not callable on a fixed layout; HPWL over all nets (same formula as placer.result_hpwl), relative excess ours v designer.',
     'Crossings: MST per non-power net (name regex, nets >12 pads skipped), straight pad-centre segments, different nets only.', '',
     '1) dose: rho(per-conn crossing diff, gap) = %.2f (raw-count diff %.2f); need >= 0.6. Median diff %.4f. Side checks (ok?, diff): %s -> %s' % (r1, r1a, med, json.dumps(chk), 'PASS' if t1 else 'FAIL'),
     '2) same board: rho(crossings, opens) over ExG 4 own + designer = %.2f (hpwl %.2f); need >= 0.8 -> %s' % (r2, r2h, 'PASS' if t2 else 'FAIL'),
     '3) baseline: placer-cost rho on (1) = %.2f; crossings - cost = %.2f; need cost < 0.4 or lead >= 0.2 -> %s' % (rh, r1 - rh, 'PASS' if t3 else 'FAIL'), '',
     'Top 5 parts by crossing excess (ours - designer) on bobc/ExG/120ch:']
for key in ['bobc', 'OpenHardwareExG', 'kitspace_120']:
    b = [n for n in names if n.startswith(key)][0]
    po, pd = res[b]['ours']['part'], res[b]['des']['part']
    ex = sorted(((po.get(r, 0) - pd.get(r, 0), r, po.get(r, 0), pd.get(r, 0)) for r in set(po) | set(pd)), reverse=True)[:5]
    W.append('- %s: %s' % (key, '; '.join('%s +%d (%d v %d)' % (r, e, a, c) for e, r, a, c in ex)))
open(R + 'word.md', 'w').write('\n'.join(W))
print('\n'.join(W[:2] + W[4:8]))
