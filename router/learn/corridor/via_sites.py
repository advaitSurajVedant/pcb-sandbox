"""E084: per-tile via scores for a net, from the E076 network (channel 2) and from a plain rule, on the same 64x64 crop grid.

Crop-level (x uint8 (9,64,64) from prior.net_crop / the corpus): model_via(prior, xs) -> (N,64,64), plain_via(x) -> (64,64).
Board-level: via_scores(board_maps_model m, g, net, prior) / plain_scores(m, g, net) -> (crop origin info, scores) via net_crop.
pick(scores, k) -> top-k tiles at least 2 apart (Chebyshev). Needs torch for the model side (uv run python).
"""
import numpy as np

G = 64


def _line(a, b):
    n = max(abs(a[0] - b[0]), abs(a[1] - b[1])) + 1
    r = np.rint(np.linspace(a[0], b[0], n)).astype(int)
    c = np.rint(np.linspace(a[1], b[1], n)).astype(int)
    return list(zip(r, c))


def _pads(x):
    own = (x[0] > 0) | (x[1] > 0)
    rr, cc = np.nonzero(own)
    return np.stack([rr, cc], 1)


def plain_via(x):
    """Tiles on the straight segments of the pad spanning tree (pads = own-pad tiles, Manhattan MST); score = -distance to the
    segment's middle (tiles off every segment get -inf)."""
    P = _pads(x)
    sc = np.full((G, G), -np.inf, np.float32)
    if len(P) < 2:
        return sc
    if len(P) > 400:
        P = P[np.linspace(0, len(P) - 1, 400).astype(int)]
    inT = [0]
    rest = list(range(1, len(P)))
    while rest:
        best = None
        for j in rest:
            dd = np.abs(P[inT] - P[j]).sum(1)
            i = int(dd.argmin())
            if best is None or dd[i] < best[0]:
                best = (dd[i], j, inT[i])
        _, j, i = best
        a, b = P[i], P[j]
        mid = (a + b) / 2.0
        for (r, c) in _line(a, b):
            s = -float(np.hypot(r - mid[0], c - mid[1]))
            if s > sc[r, c]:
                sc[r, c] = s
        inT.append(j)
        rest.remove(j)
    return sc


def model_via(prior, xs):
    return prior.predict(list(xs))[:, 2]


def pick(sc, k):
    order = np.argsort(-sc.ravel(), kind="stable")
    out = []
    for f in order:
        if len(out) >= k or not np.isfinite(sc.ravel()[f]):
            break
        r, c = divmod(int(f), G)
        if all(max(abs(r - a), abs(c - b)) >= 2 for a, b in out):
            out.append((r, c))
    return out


def via_scores(m, g, net, prior):
    """-> (crop (ox,oy,S,k), (64,64) probabilities) or None."""
    from router.learn.corridor.prior import board_maps, net_crop
    c = net_crop(board_maps(m, g), g, net)
    if c is None:
        return None
    return c[1], model_via(prior, [c[0]])[0]


def plain_scores(m, g, net):
    from router.learn.corridor.prior import board_maps, net_crop
    c = net_crop(board_maps(m, g), g, net)
    if c is None:
        return None
    return c[1], plain_via(c[0])
