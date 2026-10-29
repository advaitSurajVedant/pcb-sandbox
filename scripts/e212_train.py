import json, numpy as np, torch


def rankdata(a):
    o = np.argsort(a, kind='mergesort'); r = np.empty(len(a)); sa = a[o]
    i = 0
    while i < len(a):
        j = i
        while j + 1 < len(a) and sa[j + 1] == sa[i]:
            j += 1
        r[o[i:j + 1]] = (i + j) / 2 + 1; i = j + 1
    return r
R = [json.loads(l) for l in open('runs/builder/e212/rows.jsonl')]
R = [r for r in R if r['share'] is not None]  # 463 wires have no measurable share
tr = [r for r in R if r['split'] == 'train']
ho = [r for r in R if r['split'] != 'train']
orders = ['same', 'mirrored', 'mixed']


def f(r):
    o = [float(r['order'] == k) for k in orders]
    return o + [r['pitch_a'], r['pitch_b'], float(r['two_row']), r['rows_apart'], min(r['pins_other_layer'], 2),
                float(r['pins_other_layer'] > 0), np.log1p(r['dist']), min(r['obstacles'], 20) / 20,
                np.log1p(r['nwires']), r['idx'] / max(1, r['nwires'] - 1), r['layers']]


def X(rs):
    return np.array([f(r) for r in rs], dtype=np.float32)


Xt, Xh = X(tr), X(ho)
mu, sd = Xt.mean(0), Xt.std(0) + 1e-6
Xt, Xh = (Xt - mu) / sd, (Xh - mu) / sd
yt = np.array([[r['share'], r['changes_layer']] for r in tr], dtype=np.float32)
yh = np.array([[r['share'], r['changes_layer']] for r in ho], dtype=np.float32)


def auc(y, s):
    y = np.asarray(y); s = np.asarray(s)
    if y.min() == y.max():
        return None
    rk = rankdata(s); n1 = y.sum(); n0 = len(y) - n1
    return float((rk[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def kind(r):
    return r['order'] + ('+2row' if r['two_row'] else '')


def sub(rs):
    return {'all': np.ones(len(rs), bool), 'two_row': np.array([r['two_row'] for r in rs]),
            'mixed': np.array(['mixed' in r['order'] for r in rs]),
            'pins0': np.array([r['pins_other_layer'] == 0 for r in rs])}


S = sub(ho); St = sub(tr)


def metrics(ps, pl, y, S):
    return {k: {'n': int(mk.sum()), 'share_MAE': float(np.abs(ps[mk] - y[mk, 0]).mean()),
                'layer_AUC': auc(y[mk, 1], pl[mk])} for k, mk in S.items()}


out = {}
km = {}; kl = {}
for k in set(kind(r) for r in tr):
    s = [r for r in tr if kind(r) == k]
    km[k] = np.mean([r['share'] for r in s]); kl[k] = np.mean([r['changes_layer'] for r in s])
ps = np.array([km.get(kind(r), 0.6) for r in ho]); pl = np.array([kl.get(kind(r), .4) for r in ho])
out['order_kind_rule'] = {'heldout': metrics(ps, pl, yh, S)}
pin = np.array([float(r['pins_other_layer'] > 0) for r in ho])
out['pin_rule'] = {'heldout': metrics(np.full(len(ho), yt[:, 0].mean()), pin, yh, S)}
out['keep_all'] = {'heldout': metrics(np.ones(len(ho)), np.full(len(ho), .5), yh, S)}


def fit(model, Xa, ya, ep, seed, lr=3e-3, wd=1e-4):
    torch.manual_seed(seed)
    opt = torch.optim.Adam(model.parameters(), lr=lr, weight_decay=wd)
    Xa = torch.tensor(Xa); ya = torch.tensor(ya); n = len(Xa)
    F = torch.nn.functional
    for e in range(ep):
        p = torch.randperm(n)
        for i in range(0, n, 128):
            b = p[i:i + 128]; o = model(Xa[b])
            loss = F.l1_loss(torch.sigmoid(o[:, 0]), ya[b, 0]) + F.binary_cross_entropy_with_logits(o[:, 1], ya[b, 1])
            opt.zero_grad(); loss.backward(); opt.step()
    return model


def pred(model, Xa):
    with torch.no_grad():
        o = model(torch.tensor(Xa))
    return torch.sigmoid(o[:, 0]).numpy(), torch.sigmoid(o[:, 1]).numpy()


d = Xt.shape[1]
nn = torch.nn
mk_mlp = lambda: nn.Sequential(nn.Linear(d, 32), nn.ReLU(), nn.Dropout(.1), nn.Linear(32, 32), nn.ReLU(), nn.Linear(32, 2))
for name, mk, ep in [('logreg', lambda: nn.Linear(d, 2), 60), ('mlp', mk_mlp, 40)]:
    runs = []; trn = []
    for seed in range(3):
        m = fit(mk(), Xt, yt, ep, seed); m.eval()
        runs.append(metrics(*pred(m, Xh), yh, S)); trn.append(metrics(*pred(m, Xt), yt, St))
        if name == 'mlp':
            torch.save(m.state_dict(), 'runs/builder/e212/model/mlp_s%d.pt' % seed)

    def avg(L):
        return {k: {q: (None if L[0][k][q] is None else float(np.mean([l[k][q] for l in L])))
                    for q in ('n', 'share_MAE', 'layer_AUC')} for k in L[0]}
    out[name] = {'heldout': avg(runs), 'train': avg(trn)}
np.savez('runs/builder/e212/model/norm.npz', mu=mu, sd=sd)
json.dump(out, open('runs/builder/e212/model/metrics.json', 'w'), indent=1)
for k, v in out.items():
    print(k, {s: (round(x['share_MAE'], 3), None if x['layer_AUC'] is None else round(x['layer_AUC'], 3))
              for s, x in v['heldout'].items()})
