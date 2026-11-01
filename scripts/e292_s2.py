import json, statistics as st
import numpy as np


def _rank(x):
    x = np.asarray(x, float)
    order = np.argsort(x, kind='mergesort')
    r = np.empty(len(x))
    r[order] = np.arange(len(x))
    for v in np.unique(x):
        m = x == v
        r[m] = r[m].mean()
    return r


def spearmanr(x, y):
    return (np.corrcoef(_rank(x), _rank(y))[0, 1],)

E12 = {"LiPoSensor": 5, "avr_frs_shield": 1, "NavigationThing": 5, "clock_cb2": 5, "WeatherSpot": 4,
       "iCE40-IO": 2, "VariableGainAmplifier": 13, "kitspace_Driverino": 7}
rows = [json.loads(l) for l in open('runs/builder/e292/full/rows.jsonl')]
by = {}
for r in rows:
    by.setdefault(r['board'], []).append(r)
out = ['# E292 step 2 (informational): %d rows read (job still running)' % len(rows), '']
out.append('board | ok/dup | P0 | min/med/max opens | e12 | i0 | clean | best idx | best classes | worst classes | rho hpwl | rho rudy_over_sum | rho peak')
rh = []; rr = []; rp = []
for b, rs in sorted(by.items()):
    ok = [r for r in rs if r['status'] == 'ok' and r.get('opens') is not None]
    dup = sum(r['status'] == 'dup' for r in rs)
    o = [r['opens'] for r in ok]
    if not o:
        out.append(b + ' | no ok rows')
        continue
    e = [v for k, v in E12.items() if b.startswith(k)][0]
    i0 = [r['opens'] for r in ok if r['i'] == 0]
    best = min(ok, key=lambda r: r['opens'])
    worst = max(ok, key=lambda r: r['opens'])

    def rho(k):
        x = [r[k] for r in ok]
        if len(set(x)) < 2 or len(set(o)) < 2:
            return None
        return round(float(spearmanr(x, o)[0]), 2)
    a, c, d = rho('hpwl_mm'), rho('rudy_over_sum'), rho('rudy_peak')
    for L, v in ((rh, a), (rr, c), (rp, d)):
        if v is not None:
            L.append(v)
    bi = [r['i'] for r in ok if r['opens'] == best['opens']]
    out.append("%s | %d/%d | %d | %d/%s/%d | %d | %s | %d | %s | %s | %s | %s | %s | %s" % (
        b[:22], len(ok), dup, sum(bool(r['P0']) for r in ok), min(o), st.median(o), max(o), e, i0,
        sum(bool(r.get('clean')) for r in ok), bi, best['classes'], worst['classes'], a, c, d))


def m(L):
    return round(st.median(L), 2) if L else None


out += ['', 'median Spearman: hpwl %s, rudy_over_sum %s, rudy_peak %s (boards %d,%d,%d)' % (m(rh), m(rr), m(rp), len(rh), len(rr), len(rp))]
open('runs/builder/e292/s2.md', 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))
