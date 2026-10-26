"""E126: the trained via-spot ranker as a chooser for the finisher (router.finish.grouped_vias, --via-spots learned).

chooser(F, k, p, q, band, limit, near, c) -> [(score, x, y)], best first; scores are the negated network score.
Same code path as scripts/e125_use.learned_chooser, but the connection c comes from grouped_vias (CUR)."""
from pathlib import Path

import numpy as np

MODEL = Path("runs/builder/e125/viaspot.pt")
_NET = {}


def chooser(F, k, p, q, band, limit, near=None, c=None):
    import torch
    from router.learn.viaspot import data as D, train as T
    if "net" not in _NET:
        net = T.Net()
        net.load_state_dict(torch.load(MODEL, map_location="cpu"))
        net.eval()
        _NET["net"] = net
    net, g = _NET["net"], F.g
    win, gy, gx, X_, Y_, _ = D.box_cells(F, k, p, q, band)
    if near is not None:
        s = np.hypot(X_ - near[0][0], Y_ - near[0][1]) <= near[1]
        gy, gx, X_, Y_ = gy[s], gx[s], X_[s], Y_[s]
    if len(X_) == 0:
        return []
    arr, oy, ox = D.crop(F, k, win)
    m = {"pitch": g.g, "gx0": float(g.x0), "gy0": float(g.y0), "origin": [oy, ox], "a": list(c.a), "b": list(c.b),
         "la": D.bits(c.la), "lb": D.bits(c.lb), "nl": F.nl}
    cells = np.stack([gy - oy, gx - ox], 1).astype(np.int16)
    f = T.feats(m, cells)
    padt = T.prep(arr, "cpu")
    sc = []
    with torch.no_grad():
        for s in range(0, len(cells), 4096):
            cc = torch.from_numpy(cells[s:s + 4096].astype(np.int64))
            sc.append(net(T.patches(padt, cc), torch.from_numpy(f[s:s + 4096])).numpy())
    sc = -np.concatenate(sc)
    out, seen = [], set()
    for i in np.argsort(sc):
        key = (int(X_[i] / 0.25), int(Y_[i] / 0.25))
        if key in seen:
            continue
        seen.add(key)
        out.append((float(sc[i]), float(X_[i]), float(Y_[i])))
        if len(out) >= limit:
            break
    return out
