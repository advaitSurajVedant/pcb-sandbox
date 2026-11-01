"""E297 step 1 (informational): pairwise ranker on E292 rows, leave-one-board-out."""
import json, math, statistics as st, sys
import numpy as np
sys.path.insert(0, 'tools')
sys.path.insert(0, 'scripts')
import autopsy
E12 = {"LiPoSensor": 5, "avr_frs_shield": 1, "NavigationThing": 5, "clock_cb2": 5, "WeatherSpot": 4,
       "iCE40-IO": 2, "VariableGainAmplifier": 13, "kitspace_Driverino": 7}


def _rank(x):
    x = np.asarray(x, float)
    r = np.empty(len(x)); r[np.argsort(x, kind='mergesort')] = np.arange(len(x))
    for v in np.unique(x):
        m = x == v
        r[m] = r[m].mean()
    return r


def spearmanr(x, y):
    return (np.corrcoef(_rank(x), _rank(y))[0, 1],)

ROOT = 'runs/builder/e292/full/'
FN = ['hpwl', 'rudy_peak', 'rudy_over', 'cross_all', 'cross_sig', 'pin_dens_peak', 'dens_top3', 'edge_pads',
      'hpwl_pow', 'hpwl_sig', 'n_pads_sig', 'rudy_over_x_hpwl']


def mst(pts):
    n = len(pts)
    P = np.array(pts)
    d = np.full(n, 1e18); d[0] = 0; par = [-1] * n; done = np.zeros(n, bool); segs = []
    for _ in range(n):
        j = int(np.argmin(np.where(done, 1e18, d))); done[j] = True
        if par[j] >= 0:
            segs.append((P[par[j]], P[j]))
        dd = np.hypot(*(P - P[j]).T)
        m = (~done) & (dd < d)
        d[m] = dd[m]
        for k in np.where(m)[0]:
            par[k] = j
    return segs


def crossings(segs):
    if len(segs) < 2:
        return 0
    A = np.array([[s[0][0], s[0][1], s[1][0], s[1][1]] for s in segs])
    x1, y1, x2, y2 = [A[:, i][:, None] for i in range(4)]
    def ccw(ax, ay, bx, by, cx, cy):
        return (cy - ay) * (bx - ax) - (by - ay) * (cx - ax)
    d1 = ccw(x1, y1, x2, y2, x1.T, y1.T); d2 = ccw(x1, y1, x2, y2, x2.T, y2.T)
    d3 = ccw(x1.T, y1.T, x2.T, y2.T, x1, y1); d4 = ccw(x1.T, y1.T, x2.T, y2.T, x2, y2)
    X = (d1 * d2 < 0) & (d3 * d4 < 0)
    # ignore segments sharing an endpoint (they give 0 anyway by strict inequality)
    return int(np.triu(X, 1).sum())


def feats(path, row):
    b = autopsy.parse_board(path)
    names = b['nets']
    nets = {}
    for p in b['pads']:
        if p[7] in (0, None, ''):
            continue
        nets.setdefault(p[7], []).append((p[0], p[1]))
    allsegs, sigsegs = [], []
    hp = {'pow': 0.0, 'sig': 0.0}
    nsig = 0
    for n, pts in nets.items():
        if len(pts) < 2:
            continue
        nm = str(names[n]).upper()
        pw = any(k in nm for k in ('GND', 'VCC', 'VDD', 'VSS', '+5', '+3', 'VBUS', 'VIN', 'VBAT')) or len(pts) > 25
        xs, ys = [q[0] for q in pts], [q[1] for q in pts]
        h = (max(xs) - min(xs)) + (max(ys) - min(ys))
        hp['pow' if pw else 'sig'] += h
        if pw:
            continue  # power nets are poured/planed: not in crossing counts
        nsig += len(pts)
        s = mst(pts[:60])
        sigsegs += s
    cr_sig = crossings(sigsegs)
    allsegs = sigsegs
    x0, y0, x1, y1 = b['bbox']
    cells = {}
    edge = 0
    for p in b['pads']:
        cells[(int((p[0] - x0) // 2), int((p[1] - y0) // 2))] = cells.get((int((p[0] - x0) // 2), int((p[1] - y0) // 2)), 0) + 1
        if min(p[0] - x0, x1 - p[0], p[1] - y0, y1 - p[1]) < 1.0:
            edge += 1
    cnt = sorted(cells.values(), reverse=True)
    return [row['hpwl_mm'], row['rudy_peak'], row['rudy_over_sum'], cr_sig, cr_sig, cnt[0], sum(cnt[:3]), edge,
            hp['pow'], hp['sig'], nsig, row['rudy_over_sum'] * row['hpwl_mm']]


def load():
    rows = [json.loads(l) for l in open(ROOT + 'rows.jsonl')]
    by = {}
    seen = set()
    for r in rows:
        if r['status'] != 'ok' or r.get('opens') is None or not r.get('P0'):
            continue
        k = (r['board'], r['sha'])
        if k in seen:
            continue
        seen.add(k)
        by.setdefault(r['board'], []).append(r)
    for b, rs in by.items():
        for r in rs:
            r['f'] = feats('%s%s/%d/placed.kicad_pcb' % (ROOT, b, r['i']), r)
    return by


def zs(X):
    X = np.array(X, float); s = X.std(0); s[s == 0] = 1
    return (X - X.mean(0)) / s


def fit(boards, label, l2=1.0, iters=400):
    D = []
    for X, y in boards:
        for i in range(len(y)):
            for j in range(len(y)):
                if y[i] < y[j]:  # i better
                    D.append(X[i] - X[j])
    if not D:
        return np.zeros(len(FN))
    D = np.array(D); D = np.vstack([D, -D]); t = np.r_[np.ones(len(D) // 2), np.zeros(len(D) // 2)]
    w = np.zeros(D.shape[1])
    for _ in range(iters):
        p = 1 / (1 + np.exp(-D @ w))
        w -= 0.5 * (D.T @ (p - t) / len(D) + l2 * 0.01 * w)
    return w


def run(by, labkey):
    names = sorted(by)
    data = {}
    for b in names:
        rs = by[b]
        y = np.array([r['opens'] if labkey == 'opens' else -r['T2'] for r in rs], float)
        data[b] = (zs([r['f'] for r in rs]), y, np.array([r['opens'] for r in rs], float), rs)
    res = []
    picks = {}
    for b in names:
        X, y, o, rs = data[b]
        w = fit([(data[c][0], data[c][1]) for c in names if c != b], labkey)
        sc = X @ w
        pick = o[int(np.argmax(sc))]
        hp = o[int(np.argmin([r['hpwl_mm'] for r in rs]))]
        cw = o[min(range(len(rs)), key=lambda k: (rs[k]['rudy_over_sum'], rs[k]['rudy_peak']))]
        e = [v for k, v in E12.items() if b.startswith(k)][0]
        rho = float(spearmanr(-sc, o)[0]) if len(set(o)) > 1 else float('nan')
        picks[b] = {'model': rs[int(np.argmax(sc))]['i'], 'wl': rs[int(np.argmin([r['hpwl_mm'] for r in rs]))]['i'], 'p0': 0}
        res.append((b[:18], len(rs), pick, hp, cw, round(float(o.mean()), 1), int(o.min()), e, round(rho, 2)))
    if labkey == 'opens':
        json.dump(picks, open('runs/builder/e297/picks.json', 'w'))
    return res, data


def main():
    by = load()
    out = ['# E297 step 1 (informational): %d layouts (dedup, P0), 8 boards' % sum(len(v) for v in by.values()), '']
    for lab in ('opens', 'T2'):
        res, data = run(by, lab)
        out.append('label=%s | board | n | model | wl | crowd | random | best | e12 | rho(model,opens)' % lab)
        for r in res:
            out.append(' | '.join(str(v) for v in r))
        M = sum(r[2] for r in res); H = sum(r[3] for r in res); R = sum(r[5] for r in res); C = sum(r[4] for r in res)
        win = sum(r[2] < r[3] and r[2] < r[5] for r in res)
        worse = sum(r[2] >= r[5] for r in res)
        out.append('sums model %d wl %d crowd %d random %.1f best %d e12 %d | beats wl&random on %d/8 | not better than random on %d/8' % (
            M, H, C, R, sum(r[6] for r in res), sum(r[7] for r in res), win, worse))
        out.append('')
    # per-feature median spearman with opens (feature z-scored per board)
    med = []
    for k, n in enumerate(FN):
        v = []
        for b, rs in by.items():
            x = [r['f'][k] for r in rs]; o = [r['opens'] for r in rs]
            if len(set(x)) > 1 and len(set(o)) > 1:
                v.append(float(spearmanr(x, o)[0]))
        med.append('%s %.2f' % (n, st.median(v) if v else float('nan')))
    out.append('median per-board Spearman with opens: ' + ', '.join(med))
    open('runs/builder/e297/s1.md', 'w').write('\n'.join(out) + '\n')
    print('\n'.join(out))


if __name__ == '__main__':
    main()
