"""E075 step 2 part 2: planner verdict (zero overfull edges) with geometric / learned (max rule) / learned-raw capacity.
Run (foreground, /usr/bin/python3): scripts/e075_check2.py run K N   -> shard K of N of the 168 (board, variant) jobs
                                    scripts/e075_check2.py merge     -> runs/builder/e075/check2.json
"""
import glob
import json
import os
import sys
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
D = "runs/builder/e075"
RB = "runs/eval/fr-keepout@v40-e11-r{r}/dev-v2-rs2"
VARS = ("geom", "learned", "raw")
BUDGET = 40.0


def boards():
    ok = {}
    for r in (1, 2, 3):
        s = json.load(open(RB.format(r=r) + "/summary.json"))
        for x in s["rows"]:
            ok.setdefault(x["board"], []).append(bool(x["tiers"].get("clean_pass")))
    return {b: all(v) and len(v) == 3 for b, v in ok.items()}


def feats(m, g):
    """Same features as scripts/e075_labels.py (without the track counts). Returns X, idx (kind, l, y, x)."""
    W, H, T, x0, y0, t, blk = g["W"], g["H"], g["T"], g["x0"], g["y0"], g["t"], g["blk"]
    pc = np.zeros((H, W), np.int32)
    for p in m["pads"]:
        cx, cy = (p["rect"][0] + p["rect"][2]) / 2, (p["rect"][1] + p["rect"][3]) / 2
        tx, ty = min(W - 1, max(0, int((cx - x0) / T))), min(H - 1, max(0, int((cy - y0) / T)))
        pc[ty, tx] += 1
    bs = np.zeros((2, H, W), np.float32)
    for l in range(2):
        for y in range(H):
            for x in range(W):
                bs[l, y, x] = blk[l, y * t:(y + 1) * t, x * t:(x + 1) * t].mean()
    rows, idx = [], []
    bw = (m["bbox"][2] - m["bbox"][0], m["bbox"][3] - m["bbox"][1])
    for kind, cap in ((0, g["capE"]), (1, g["capS"])):
        for l in range(2):
            for y in range(H):
                for x in range(W):
                    if kind == 0:
                        if x >= W - 1:
                            continue
                        x2, y2 = x + 1, y
                        cx_, cy_ = (x + 1) * T, (y + .5) * T
                        cl = blk[l, y * t:(y + 1) * t, min(blk.shape[2] - 1, (x + 1) * t)]
                    else:
                        if y >= H - 1:
                            continue
                        x2, y2 = x, y + 1
                        cx_, cy_ = (x + .5) * T, (y + 1) * T
                        cl = blk[l, min(blk.shape[1] - 1, (y + 1) * t), x * t:(x + 1) * t]
                    de = min(cx_, cy_, bw[0] - cx_, bw[1] - cy_)
                    rows.append([cap[l, y, x], pc[y, x], pc[y2, x2], bs[l, y, x], bs[l, y2, x2],
                                 1 - cl.mean(), l, de, m["w"], m["clr"], kind])
                    idx.append((kind, l, y, x))
    return np.array(rows, np.float32), np.array(idx, np.int32)


def prep(X):
    X = X.copy()
    for i in (0, 1, 2):
        X[:, i] = np.log1p(X[:, i])
    X[:, 7] = np.log1p(np.maximum(X[:, 7], 0))
    return X


def predict(Wz, X):
    h = (prep(X) - Wz["mu"]) / Wz["sd"]
    h = np.maximum(h @ Wz["0_weight"].T + Wz["0_bias"], 0)
    h = np.maximum(h @ Wz["2_weight"].T + Wz["2_bias"], 0)
    p = (h @ Wz["4_weight"].T + Wz["4_bias"]).reshape(-1)
    return np.ceil(np.maximum(p, 0) - 1e-6)


def job(a):
    name, var, fold = a
    out = f"{D}/check2/{name}__{var}.json"
    if os.path.exists(out):
        return
    from router.plan.extract import extract
    from router.plan.traffic import plan
    res = dict(board=name, var=var)
    try:
        m = extract(f"{RB.format(r=1)}/{name}/s0/input.kicad_pcb")

        def capfn(m_, g):
            if var == "geom":
                return
            Wz = dict(np.load(f"{D}/w_{'used' if var == 'learned' else 'raw'}_fold{fold}.npz"))
            X, idx = feats(m_, g)
            lc = predict(Wz, X)
            cap = lc if var == "raw" else np.maximum(lc, X[:, 0])
            for (k, l, y, x), c in zip(idx, cap):
                (g["capE"] if k == 0 else g["capS"])[l, y, x] = int(c)
        p = plan(m, BUDGET, capfn=capfn)
        res.update(overfull=len(p["overfull"]), unrouted=p["unrouted"], rounds=p["rounds"], seconds=p["seconds"],
                   room=len(p["overfull"]) == 0 and p["unrouted"] == 0)
    except Exception as e:  # noqa: BLE001
        res["error"] = repr(e)[:200]
    json.dump(res, open(out, "w"))


def merge():
    truth = boards()
    folds = json.load(open(f"{D}/folds.json"))
    hard = {os.path.basename(f)[:-5].split(".")[0] for f in glob.glob("runs/builder/e074/*.json")
            if not f.endswith(("drc.json", "plan.json")) and json.load(open(f)).get("set") == "B"}
    rows = {}
    for f in glob.glob(f"{D}/check2/*.json"):
        r = json.load(open(f))
        rows.setdefault(r["board"], {})[r["var"]] = r
    summ = {}
    for v in VARS:
        tp = fp = tn = fn = err = 0
        for b, c in truth.items():
            r = rows.get(b, {}).get(v)
            if r is None or "error" in r:
                err += 1
                continue
            if c:
                tp += r["room"]
                fn += not r["room"]
            else:
                fp += r["room"]
                tn += not r["room"]
        bal = 0.5 * (tp / max(1, tp + fn) + tn / max(1, tn + fp))
        nroom = sum(1 for b in rows if rows[b].get(v, {}).get("room"))
        summ[v] = dict(tp=tp, fn=fn, fp=fp, tn=tn, errors=err, balanced_acc=round(bal, 3), boards_room=nroom,
                       hard17_room=sum(1 for b in hard if rows.get(b, {}).get(v, {}).get("room")))
    json.dump(dict(summary=summ, clean_all3=sum(truth.values()), boards=len(truth), rows=rows), open(f"{D}/check2.json", "w"),
              indent=1)
    print(json.dumps(summ))


if __name__ == "__main__":
    os.makedirs(f"{D}/check2", exist_ok=True)
    if sys.argv[1] == "merge":
        merge()
    else:
        k, n = int(sys.argv[2]), int(sys.argv[3])
        folds = json.load(open(f"{D}/folds.json"))
        fold_of = {b: int(f) for f, v in folds.items() for b in v}
        jobs = [(b, v, fold_of[b]) for b in sorted(boards()) for v in VARS]
        jobs = [j for i, j in enumerate(jobs) if i % n == k]
        with Pool(16) as pool:
            pool.map(job, jobs, chunksize=1)
        print(len(jobs), "done")
