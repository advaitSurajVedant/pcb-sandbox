"""E275 step 3: fan-start model vs 45-degree rule / median / linear LS. Board-split, numpy only."""
import json, numpy as np
R = json.load(open("runs/builder/e275/rows.json"))
HOLD = {"karabas-nano", "srambo"}
def isbig(r): return any(h in r["board"].lower() for h in HOLD)
def base(r):
    return [1, r["wires"], r["pitch_wide"], r["pitch_narrow"], r["row_dist"], r["rule"]]
def nonlin(r):
    w, pw, pn, d, ru = r["wires"], r["pitch_wide"], r["pitch_narrow"], r["row_dist"], r["rule"]
    return base(r) + [np.log1p(d), np.log1p(w), pw / pn, np.log(pw / pn), min(d, 20), w * ru, (w - 1) * pw, float(d < 8)]
def l1fit(X, y, lam=1.0, it=60):
    w = np.ones(len(y)); mu = X.mean(0); sd = X.std(0); sd[sd == 0] = 1; mu[0] = 0; sd[0] = 1
    Z = (X - mu) / sd
    for _ in range(it):
        W = np.diag(w); A = Z.T @ W @ Z + lam * np.eye(Z.shape[1]); A[0, 0] -= lam
        b = np.linalg.solve(A, Z.T @ W @ y)
        w = 1 / np.maximum(np.abs(y - Z @ b), 0.1)
    return lambda X2: ((X2 - mu) / sd) @ b
def run(train, test):
    y = np.array([r["label"] for r in train]); out = {}
    out["rule"] = np.array([r["rule"] for r in test])
    out["median"] = np.full(len(test), np.median(y))
    Xb = np.array([base(r) for r in train], float); Xbt = np.array([base(r) for r in test], float)
    b = np.linalg.lstsq(Xb, y, rcond=None)[0]; out["linear"] = Xbt @ b; trlin = Xb @ b
    Xn = np.array([nonlin(r) for r in train], float); Xnt = np.array([nonlin(r) for r in test], float)
    f = l1fit(Xn, y, 5.0); out["model"] = np.clip(f(Xnt), 0, None); trm = np.clip(f(Xn), 0, None)
    return out, {"model": trm, "linear": trlin, "rule": np.array([r["rule"] for r in train]),
                 "median": np.full(len(train), np.median(y))}, y
boards = sorted({r["board"] for r in R if not isbig(r)})
rng = np.random.RandomState(0); rng.shuffle(boards)
fold = {b: i % 5 for i, b in enumerate(boards)}
pred = {k: {} for k in ["rule", "median", "linear", "model"]}
trainerr = {k: [] for k in pred}
for i in range(len(R)): pass
idx_pred = {k: np.full(len(R), np.nan) for k in pred}
for k5 in range(6):  # 5 folds + fold 5 = karabas/srambo held out, trained on all others
    if k5 < 5:
        te = [i for i, r in enumerate(R) if not isbig(r) and fold[r["board"]] == k5]
        tr = [i for i, r in enumerate(R) if not isbig(r) and fold[r["board"]] != k5]
    else:
        te = [i for i, r in enumerate(R) if isbig(r)]; tr = [i for i, r in enumerate(R) if not isbig(r)]
    out, trp, y = run([R[i] for i in tr], [R[i] for i in te])
    for k in pred:
        idx_pred[k][te] = out[k]; trainerr[k].append(np.abs(trp[k] - y).mean())
lab = np.array([r["label"] for r in R]); wr = np.array([r["wires"] for r in R])
big = np.array([isbig(r) for r in R]); kn = np.array(["karabas" in r["board"].lower() for r in R])
sr = np.array(["srambo" in r["board"].lower() for r in R])
def mae(k, m): return float(np.abs(idx_pred[k][m] - lab[m]).mean()) if m.sum() else float("nan")
sets = {"held-out all (cv)": np.ones(len(R), bool), "wires>=8": wr >= 8, "karabas-nano": kn, "srambo": sr, "kn+sr": big}
L = ["| set (n) | rule | median | linear | model |", "|---|---|---|---|---|"]
res = {}
for n, m in sets.items():
    res[n] = {k: mae(k, m) for k in pred}
    L.append(f"| {n} ({int(m.sum())}) | " + " | ".join(f"{res[n][k]:.2f}" for k in pred) + " |")
L.append("| train MAE (mean over folds) | " + " | ".join(f"{np.mean(trainerr[k]):.2f}" for k in pred) + " |")
a = res["held-out all (cv)"]; best = min(a["median"], a["linear"], a["rule"])
go = a["model"] <= 0.8 * best and res["kn+sr"]["model"] <= res["kn+sr"]["rule"]
L.append(f"\nbest plain overall {best:.2f}; model/best = {a['model']/best:.2f}; GO = {go}")
# worst misses
err = np.abs(idx_pred["model"] - lab); o = np.argsort(-err)[:5]
L.append("worst model misses: " + "; ".join(f"{R[i]['board'][:18]} {R[i]['a']}-{R[i]['b']} w{R[i]['wires']} d{R[i]['row_dist']} label {lab[i]} pred {idx_pred['model'][i]:.1f}" for i in o))
open("runs/builder/e275/s2.md", "w").write("\n".join(L) + "\n")
pj = [{"board": R[i]["board"], "a": R[i]["a"], "b": R[i]["b"], "wires": R[i]["wires"],
       "pred_fan_start_mm": round(float(idx_pred["model"][i]), 2), "label_mm": lab[i], "rule_mm": R[i]["rule"]}
      for i in range(len(R)) if big[i]]
json.dump(pj, open("runs/builder/e275/pred.json", "w"), indent=1)
print("\n".join(L)[:1800])
