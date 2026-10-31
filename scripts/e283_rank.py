"""E283 s1: rank dev-v2 bundles by model / plain / length rule vs designer's kept share (once per wire)."""
import glob, json, sys
import numpy as np
sys.path.insert(0, '.')
from router.core.keepcalls import _vec, M

m = np.load(M / 'mlp_np.npz')
sig = lambda z: 1 / (1 + np.exp(-z))


def pred(rows):
    X = (np.array([_vec(r) for r in rows], dtype=np.float32) - m['mu']) / m['sd']
    o = 0
    for s in range(3):
        h = np.maximum(X @ m['W0_%d' % s].T + m['b0_%d' % s], 0)
        h = np.maximum(h @ m['W1_%d' % s].T + m['b1_%d' % s], 0)
        o = o + (h @ m['W2_%d' % s].T + m['b2_%d' % s]) / 3
    return sig(o[:, 0])


def rank(a):
    o = np.argsort(a, kind='mergesort'); r = np.empty(len(a)); sa = np.asarray(a)[o]; i = 0
    while i < len(a):
        j = i
        while j + 1 < len(a) and sa[j + 1] == sa[i]:
            j += 1
        r[o[i:j + 1]] = (i + j) / 2; i = j + 1
    return r


def spear(a, b):
    if len(a) < 3:
        return None
    ra, rb = rank(np.array(a)), rank(np.array(b))
    if ra.std() == 0 or rb.std() == 0:
        return None
    return float(np.corrcoef(ra, rb)[0, 1])


B = []  # one per bundle
for f in sorted(glob.glob('runs/builder/e212/rows/*.json')):
    pass
names = [i.split('__', 1)[1] for i in json.load(open('data/manifests/dev-v2.json'))['ids']]
for n in names:
    rows = json.load(open('runs/builder/e212/rows/%s.json' % n))
    rows = [r for r in rows if r['share'] is not None and r['len'] > 0]
    if not rows:
        continue
    p = pred(rows)
    by = {}
    for r, pp in zip(rows, p):
        by.setdefault(r['bundle'], []).append((r, pp))
    for bk, L in sorted(by.items()):
        ln = sum(r['len'] for r, _ in L)
        sbs = sum(r['len'] * r['share'] for r, _ in L)
        B.append(dict(board=n, bk=bk, nw=len(L), len=ln, sbs=sbs, act=sbs / ln, model=float(np.mean([q for _, q in L])),
                      lenrule=ln))
denom = sum(b['sbs'] for b in B)


def evalset(S):
    den = sum(b['sbs'] for b in S)
    out = {'n_bundles': len(S), 'denominator_mm': round(den, 1)}
    for name, key in [('model', lambda b: -b['model']), ('plain', lambda b: b['bk']), ('length', lambda b: -b['lenrule'])]:
        cov = 0
        bys = {}
        for b in S:
            bys.setdefault(b['board'], []).append(b)
        for bl in bys.values():
            o = sorted(bl, key=key)
            cov += sum(b['sbs'] for b in o[:(len(o) + 1) // 2])
        sp_val = {'model': spear([b['model'] for b in S], [b['act'] for b in S]),
                  'plain': spear([-b['bk'] for b in S], [b['act'] for b in S]),
                  'length': spear([b['lenrule'] for b in S], [b['act'] for b in S])}[name]
        out[name] = {'spearman': None if sp_val is None else round(sp_val, 3), 'top_half_cov': round(cov / den, 3) if den else None}
    return out


res = {'all': evalset(B)}
for n in ('Aleste-520EX_aleste',):
    pass
for tag in ('karabas', 'srambo', 'P8000'):
    S = [b for b in B if tag.lower() in b['board'].lower()]
    if S:
        res[S[0]['board']] = evalset(S)
res['excluded_train_boards'] = 0
res['boards_with_bundles'] = len({b['board'] for b in B})
json.dump(res, open('runs/builder/e283/s1.json', 'w'), indent=1)
for k, v in res.items():
    print(k, json.dumps(v) if isinstance(v, dict) else v)
