"""E076 planner prior: per-net corridor probabilities from the trained U-Net, as extra tile cost for the traffic planner.

board_maps/net_crop build the same 9 channels as scripts/e076_corpus.py (own pads F/B, other pads F/B, through-hole, blocked,
edge, density, crowd; uint8 0..255) but from the planner's model dict and grid (numpy only; the corpus builder reads pcbnew
objects, so the two are twins, kept in the same channel order). Prior(model_path).chunk_pen(m, g, chunks, w) -> per chunk
None or dict(L=[2*N], V=[N]) of  -w*log(p+1e-3)  averaged over the chunk's nets. Nets whose pad span needs a downscale
above KMAX get no prior. Runs under `uv run python` (torch), not pcbnew.
"""
import math

import numpy as np

G = 64
MARGIN = 6
KMAX = 4
NCH = 9


def _cov(arr, rect, x0, y0, T):
    H, W = arr.shape
    a, b, c, d = rect
    i0, i1 = max(0, int((a - x0) / T)), min(W - 1, int((c - x0) / T))
    j0, j1 = max(0, int((b - y0) / T)), min(H - 1, int((d - y0) / T))
    for j in range(j0, j1 + 1):
        oy = min(d, y0 + (j + 1) * T) - max(b, y0 + j * T)
        for i in range(i0, i1 + 1):
            ox = min(c, x0 + (i + 1) * T) - max(a, x0 + i * T)
            if ox > 0 and oy > 0:
                arr[j, i] += ox * oy / (T * T)


def board_maps(m, g):
    W, H, T, x0, y0 = g["W"], g["H"], g["T"], g["x0"], g["y0"]
    allp = np.zeros((2, H, W), np.float32)
    tht = np.zeros((H, W), np.float32)
    dens = np.zeros((H, W), np.float32)
    by = {}
    for p in m["pads"]:
        nm = p["net"] or None
        if nm:
            by.setdefault(nm, dict(cov=np.zeros((2, H, W), np.float32), rects=[]))
            by[nm]["rects"].append(p["rect"])
        for l in p["layers"]:
            _cov(allp[l], p["rect"], x0, y0, T)
            if nm:
                _cov(by[nm]["cov"][l], p["rect"], x0, y0, T)
        if p["layers"] == [0, 1]:
            _cov(tht, p["rect"], x0, y0, T)
        i, j = int((p["x"] - x0) / T), int((p["y"] - y0) / T)
        if 0 <= i < W and 0 <= j < H:
            dens[j, i] += 1
    blocked = np.zeros((H, W), np.float32)
    for a in m["areas"]:
        _cov(blocked, a["rect"], x0, y0, T)
    jj, ii = np.mgrid[0:H, 0:W]
    edge = np.minimum(np.minimum(np.minimum(ii, W - 1 - ii), np.minimum(jj, H - 1 - jj)) / 8.0, 1.0).astype(np.float32)
    crowd = np.zeros((H, W), np.float32)
    for d in by.values():
        R = d["rects"]
        if len(R) < 2:
            continue
        i0, i1 = max(0, int((min(r[0] for r in R) - x0) / T)), min(W - 1, int((max(r[2] for r in R) - x0) / T))
        j0, j1 = max(0, int((min(r[1] for r in R) - y0) / T)), min(H - 1, int((max(r[3] for r in R) - y0) / T))
        crowd[j0:j1 + 1, i0:i1 + 1] += 1
    return dict(allp=allp, tht=np.minimum(tht, 1), blocked=np.minimum(blocked, 1.0), edge=edge,
                dens=np.minimum(dens / 8.0, 1.0), crowd=np.minimum(crowd / 10.0, 1.0), by=by)


def net_crop(bm, g, net):
    """-> (x uint8 (9,64,64), (ox, oy, S, k)) or None. Same crop rule as the corpus (span + margin, area mean when k>1)."""
    W, H, T, x0, y0 = g["W"], g["H"], g["T"], g["x0"], g["y0"]
    d = bm["by"].get(net)
    if d is None or len(d["rects"]) < 2:
        return None
    R = d["rects"]
    i0, j0 = int((min(r[0] for r in R) - x0) / T), int((min(r[1] for r in R) - y0) / T)
    i1, j1 = int((max(r[2] for r in R) - x0) / T), int((max(r[3] for r in R) - y0) / T)
    k = int(math.ceil((max(i1 - i0, j1 - j0) + 1 + 2 * MARGIN) / G))
    if k > KMAX:
        return None
    S = G * k
    ox, oy = (i0 + i1) // 2 - S // 2, (j0 + j1) // 2 - S // 2
    sx0, sx1, sy0, sy1 = max(0, ox), min(W, ox + S), max(0, oy), min(H, oy + S)
    if sx1 <= sx0 or sy1 <= sy0:
        return None
    own = d["cov"]
    oth = np.clip(bm["allp"] - own, 0, 1)
    chans = [np.clip(own[0], 0, 1), np.clip(own[1], 0, 1), oth[0], oth[1], bm["tht"], bm["blocked"], bm["edge"],
             bm["dens"], bm["crowd"]]
    full = np.zeros((NCH, S, S), np.float32)
    for c, arr in enumerate(chans):
        full[c, sy0 - oy:sy1 - oy, sx0 - ox:sx1 - ox] = arr[sy0:sy1, sx0:sx1]
    out = np.ones((S, S), np.float32)
    out[sy0 - oy:sy1 - oy, sx0 - ox:sx1 - ox] = 0
    full[5] = np.maximum(full[5], out)
    if k > 1:
        full = full.reshape(NCH, G, k, G, k).mean((2, 4))
    return (full * 255 + 0.5).astype(np.uint8), (ox, oy, S, k)


class Prior:
    def __init__(self, model_path, device=None):
        import torch
        from router.learn.corridor.train import UNet
        self.torch = torch
        self.dev = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.model = UNet().to(self.dev)
        self.model.load_state_dict(torch.load(model_path, map_location=self.dev))
        self.model.eval()

    def predict(self, xs, bs=64):
        torch = self.torch
        out = []
        with torch.no_grad():
            for i in range(0, len(xs), bs):
                xb = torch.from_numpy(np.stack(xs[i:i + bs])).to(self.dev).float() / 255.0
                out.append(torch.sigmoid(self.model(xb)).cpu().numpy())
        return np.concatenate(out)  # N,3,64,64

    def net_pen(self, m, g, w=1.0):
        """{net: float32 (3,H,W) of -w*log(p+1e-3) for F, B, via; tiles outside the net's crop get the maximum}."""
        bm = board_maps(m, g)
        crops = []
        for n in sorted({c["net"] for c in m["conns"]}):
            c = net_crop(bm, g, n)
            if c is not None:
                crops.append((n, c))
        if not crops:
            return {}
        P = self.predict([c[0] for _, c in crops])
        W, H = g["W"], g["H"]
        res = {}
        for (n, (_, (ox, oy, S, k))), p in zip(crops, P):
            if k > 1:
                p = np.repeat(np.repeat(p, k, 1), k, 2)
            pen = np.full((3, H, W), w * -math.log(1e-3), np.float32)
            sx0, sx1, sy0, sy1 = max(0, ox), min(W, ox + S), max(0, oy), min(H, oy + S)
            pen[:, sy0:sy1, sx0:sx1] = -w * np.log(p[:, sy0 - oy:sy1 - oy, sx0 - ox:sx1 - ox] + 1e-3)
            res[n] = pen
        return res

    def chunk_pen(self, m, g, chunks, w=1.0):
        by = self.net_pen(m, g, w)
        N = g["W"] * g["H"]
        out = []
        for ch in chunks:
            ps = [by[m["conns"][i]["net"]] for i in ch["ids"] if m["conns"][i]["net"] in by]
            if not ps:
                out.append(None)
                continue
            a = (sum(ps) / len(ps)).astype(np.float64)
            out.append(dict(L=a[:2].reshape(-1).tolist(), V=a[2].reshape(-1).tolist()))
        return out
