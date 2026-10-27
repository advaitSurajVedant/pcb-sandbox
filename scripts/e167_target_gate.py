"""E167 s5: score the via-open MLP + crossing baseline on PSLab, 120-channel, Aleste from the Referee's v40 runs.
Writes runs/builder/e167/target_gate.json and prints one summary line."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import e167_data as D
import e167_train as T

root = D.root
BOARDS = {"PSLab": "pcbench__kitspace_PSLab", "120ch": "pcbench__kitspace_120-channel-test-board",
          "Aleste": "pcbench__Aleste-520EX_aleste"}
RUNS = ["c1", "c2", "c3"]


def key(net, a, b):
    p = sorted([(round(a[0], 1), round(a[1], 1)), (round(b[0], 1), round(b[1], 1))])
    return (net, tuple(p[0]), tuple(p[1]))


rows = T.load_rows("runs/builder/e167/rows")
X = T.feature_matrix(rows)
y = np.array([1 if r["label"] == "open_via" else 0 for r in rows])
pred = {s: T.fit_torch(X, y, 16, s) for s in (0, 1, 2)}  # 3 seeds averaged
out = {}
for short, name in BOARDS.items():
    ap = {r: json.load(open(root / f"runs/autopsy/fr-keepout@v40-e13-{r}/dev-v2-rs2/{name}.json")) for r in RUNS}
    inp = root / ap["c1"]["input"]
    bi = D.A.parse_board(inp)
    seg = D.A.ratsnest(bi, max_pads=5000)
    nconn = len(seg)
    cand = {}
    for s in seg:
        cand[key(bi["nets"][s[4]], s[:2], s[2:4])] = (s[:2], s[2:4], bi["nets"][s[4]])
    vias = {r: set() for r in RUNS}
    for r in RUNS:
        for o in ap[r]["list"]:
            k = key(o["net"], o["a"], o["b"])
            cand.setdefault(k, (o["a"], o["b"], o["net"]))
            if o["class"] == "via":
                vias[r].add(k)
    keys = list(cand)
    segs = [[*cand[k][0], *cand[k][1], hash(cand[k][2]) & 0xffff] for k in keys]
    fe = D.feats(bi, segs, bi["bbox"])
    for f in fe:
        f.update(layers=len(bi["layers"]), board_conns=nconn)
    Xb = T.feature_matrix(fe)
    mlp = np.mean([pred[s](Xb) for s in pred], axis=0)
    base = T.baseline_score(fe)
    res = {"conns": len(keys), "via_opens_per_run": {r: len(vias[r]) for r in RUNS}}
    for lab, ypos in (("ge2of3", np.array([1 if sum(k in vias[r] for r in RUNS) >= 2 else 0 for k in keys])),
                      ("c3", np.array([1 if k in vias["c3"] else 0 for k in keys]))):
        res[lab] = {"pos": int(ypos.sum()), "mlp": {"auc": T.auc(ypos, mlp), "recall50": None},
                    "baseline": {"auc": T.auc(ypos, base), "recall50": None}}
        for nm, s in (("mlp", mlp), ("baseline", base)):
            idx = np.argsort(-s, kind="mergesort")[:50]
            res[lab][nm]["recall50"] = float(ypos[idx].sum() / ypos.sum()) if ypos.sum() else None
            res[lab][nm]["top10pct_recall"] = T.topk_recall(ypos, s, 0)
    out[short] = res
wins = sum(1 for v in out.values() if v["ge2of3"]["mlp"]["recall50"] is not None
           and v["ge2of3"]["mlp"]["recall50"] > v["ge2of3"]["baseline"]["recall50"])
out["gate"] = {"boards_mlp_recall_higher": wins, "pass": wins >= 2}
Path("runs/builder/e167/target_gate.json").write_text(json.dumps(out, indent=1))
for k, v in out.items():
    if k == "gate":
        print("gate", v)
    else:
        g = v["ge2of3"]
        print(k, v["conns"], v["via_opens_per_run"], "pos", g["pos"], "mlp", g["mlp"], "base", g["baseline"])
