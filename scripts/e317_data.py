"""E317 step 1: crossing pictures + labels + baselines. usage: e317_data.py [workers]
Reads runs/builder/e224/<board>.json rows (crossing point, who changes layer), re-parses each INPUT board for
pads/edges/ratsnest (no designer copper in the picture: it would leak the label).
Picture 8 x 64 x 64, 0.25 mm/px, centred on the crossing: 0 pads top-only, 1 pads bottom-only, 2 pads thru/inner,
3 board edge, 4 this bundle's pin lines, 5 the crossing net's pin lines, 6 other signal pin lines, 7 power-net pads.
Writes runs/builder/e317/pics.npz (X packed bits, y, board index, hand features) and data.json."""
import importlib.util, json, sys, random
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np

sys.path.insert(0, ".")
from router.crossfeat import CLASSES
E224 = Path("runs/builder/e224")
OUT = Path("runs/builder/e317")
S, PX = 64, 0.25
HF = ["bw", "blen", "n_cross_same", "nl", "n_s_pads", "sin_ang", "s_pin_main_frac", "b_pin_main_frac", "crowd_top", "crowd_bot", "crowd_in"]


def load():
    spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
    A = importlib.util.module_from_spec(spec)
    sys.modules["autopsy"] = A
    spec.loader.exec_module(A)
    return A


def draw_line(img, ch, x1, y1, x2, y2, ox, oy):
    n = int(max(abs(x2 - x1), abs(y2 - y1)) / (PX / 2)) + 2
    t = np.linspace(0, 1, n)
    ix = ((x1 + (x2 - x1) * t - ox) / PX).astype(int)
    iy = ((y1 + (y2 - y1) * t - oy) / PX).astype(int)
    ok = (ix >= 0) & (ix < S) & (iy >= 0) & (iy < S)
    img[ch, iy[ok], ix[ok]] = 1


def one(n):
    try:
        rows = json.load(open(E224 / (n + ".json"))).get("rows", [])
        if not rows:
            return n, None
        A = load()
        inp = Path.home() / "pcb-data/pcbench" / n / "unrouted.kicad_pcb"
        bi = A.parse_board(inp)
        seg = A.ratsnest(bi, max_pads=5000)
        found = A.find_bundles(bi, str(inp), seg)
        names = bi["nets"]
        nl = len(bi["layers"])
        pw = {i for i, nm in enumerate(names) if nm and A._is_power(nm)}
        X = np.zeros((len(rows), 8, S, S), np.uint8)
        H = np.zeros((len(rows), len(HF)), np.float32)
        y = np.zeros(len(rows), np.int8)
        for k, r in enumerate(rows):
            px, py = r["p"]
            ox, oy = px - S * PX / 2, py - S * PX / 2
            img = X[k]
            for p in bi["pads"]:
                if abs(p[0] - px) > 12 or abs(p[1] - py) > 12:
                    continue
                w, h = (p[3], p[2]) if abs(p[4]) % 180 > 45 and abs(p[4]) % 180 < 135 else (p[2], p[3])
                x0, x1 = int((p[0] - w / 2 - ox) / PX), int((p[0] + w / 2 - ox) / PX) + 1
                y0, y1 = int((p[1] - h / 2 - oy) / PX), int((p[1] + h / 2 - oy) / PX) + 1
                top, bot = p[6] & 1, (p[6] >> (nl - 1)) & 1
                ch = 7 if p[7] in pw else 2 if (top and bot) or not (top or bot) else 0 if top else 1
                img[ch, max(0, y0):max(0, min(S, y1)), max(0, x0):max(0, min(S, x1))] = 1
            for e in bi["edges"]:
                for i in range(0, len(e) - 3, 2):
                    draw_line(img, 3, e[i], e[i + 1], e[i + 2], e[i + 3], ox, oy)
            bn = {bi_n for bi_n in found[r["bundle"]]["nets"]} if r["bundle"] < len(found) else set()
            for s in seg:
                if min(s[0], s[2]) > px + 9 or max(s[0], s[2]) < px - 9 or min(s[1], s[3]) > py + 9 or max(s[1], s[3]) < py - 9:
                    continue
                nm = names[s[4]]
                if nm in bn:
                    ch = 4
                elif nm == r["net"]:
                    ch = 5
                elif s[4] in pw:
                    continue
                else:
                    ch = 6
                draw_line(img, ch, s[0], s[1], s[2], s[3], ox, oy)
            H[k] = [r["f"][f] for f in HF]
            y[k] = CLASSES.index(r["who"])
        return n, (np.packbits(X.reshape(len(rows), -1), axis=1), y, H, [r["bundle"] for r in rows])
    except Exception as e:
        return n, str(e)[:200]


def bal_acc(y, p, classes):
    r = [float((p[y == c] == c).mean()) for c in classes if (y == c).any()]
    return float(np.mean(r))


def softmax_fit(A, y, k=4, it=1500, lr=0.3, l2=1e-2):
    W = np.zeros((A.shape[1], k))
    cnt = np.bincount(y, minlength=k).astype(float)
    sw = (1.0 / np.maximum(cnt, 1))[y] * len(y) / k
    Y = np.eye(k)[y]
    for _ in range(it):
        Z = A @ W
        Z -= Z.max(1, keepdims=True)
        P = np.exp(Z)
        P /= P.sum(1, keepdims=True)
        W -= lr * (A.T @ (sw[:, None] * (P - Y)) / len(y) + l2 * W)
    return W


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    names = sorted(f.stem for f in E224.glob("*.json") if f.stem not in ("read_data", "summary") and "aleste" not in f.stem.lower())
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 16) as ex:
        res = dict(ex.map(one, names))
    errs = {n: r for n, r in res.items() if isinstance(r, str)}
    ok = {n: r for n, r in res.items() if r is not None and not isinstance(r, str)}
    bn = sorted(ok)
    Xp = np.concatenate([ok[n][0] for n in bn]); y = np.concatenate([ok[n][1] for n in bn]).astype(int)
    H = np.concatenate([ok[n][2] for n in bn])
    bidx = np.concatenate([[i] * len(ok[n][1]) for i, n in enumerate(bn)])
    np.savez_compressed(OUT / "pics.npz", X=Xp, y=y, H=H, board=bidx, boards=np.array(bn), hf=np.array(HF), classes=np.array(CLASSES))
    cnt = np.bincount(y, minlength=4)
    out = {"crossings": int(len(y)), "boards": len(bn), "errors": len(errs), "first_err": list(errs.items())[:1],
           "count": dict(zip(CLASSES, map(int, cnt))), "share": dict(zip(CLASSES, [round(float(c) / len(y), 3) for c in cnt])),
           "picture": "8x64x64 at 0.25mm/px, bits packed in pics.npz X", "hand_features": HF}
    # baselines: 5 folds grouped by board
    order = list(range(len(bn))); random.Random(317).shuffle(order)
    fold_of = {b: i % 5 for i, b in enumerate(order)}
    fo = np.array([fold_of[b] for b in bidx])
    wires = H[:, 0]
    rule = np.where(wires > 1, 0, 1)   # narrower side dives: one wire vs the bundle's wires
    Z = H.copy()
    for j in (0, 1, 2, 4, 8, 9, 10):
        Z[:, j] = np.log1p(Z[:, j])
    ra, rd, lr_a, lr_d = [], [], [], []
    for f in range(5):
        tr, he = fo != f, fo == f
        mu, sd = Z[tr].mean(0), Z[tr].std(0) + 1e-6
        A = np.hstack([(Z - mu) / sd, np.ones((len(Z), 1))])
        W = softmax_fit(A[tr], y[tr])
        pr = (A[he] @ W).argmax(1)
        ra.append(bal_acc(y[he], rule[he], range(4)))
        lr_a.append(bal_acc(y[he], pr, range(4)))
        d = y[he] < 2
        rd.append(bal_acc(y[he][d], rule[he][d], range(2)))
        pd_ = (A[he] @ W)[:, :2].argmax(1)
        lr_d.append(bal_acc(y[he][d], pd_[d], range(2)))
    r3 = lambda v: [round(x, 3) for x in v]
    out["held_balanced_acc"] = {
        "a_narrower_rule": {"4class_folds": r3(ra), "4class_mean": round(float(np.mean(ra)), 3), "single_vs_bundle_folds": r3(rd), "single_vs_bundle_mean": round(float(np.mean(rd)), 3)},
        "b_logreg_hand": {"4class_folds": r3(lr_a), "4class_mean": round(float(np.mean(lr_a)), 3), "single_vs_bundle_folds": r3(lr_d), "single_vs_bundle_mean": round(float(np.mean(lr_d)), 3)}}
    out["stop"] = bool(len(y) < 2000 or (cnt / len(y)).min() < 0.10)
    out["min_class_share"] = round(float((cnt / len(y)).min()), 3)
    (OUT / "data.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out)[:1800])


if __name__ == "__main__":
    main()
