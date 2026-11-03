"""E319 s1: first-pass net lists. O = nets of the via-cause opens of fr-keepout@v40-e14-c2 (autopsy); M = nets of E167's
MLP top-K connections (K = oracle's connection count) scored over the board's ratsnest (3 seeds averaged, as the
target gate). Writes runs/builder/e319/<b>_{O,M}_nets.txt and lists.json. Run from the repo root."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import e167_data as D
import e167_train as T

root = D.root
BOARDS = {"PSLab": "pcbench__kitspace_PSLab", "120ch": "pcbench__kitspace_120-channel-test-board"}
OUT = Path("runs/builder/e319")
OUT.mkdir(parents=True, exist_ok=True)


def key(net, a, b):
    p = sorted([(round(a[0], 1), round(a[1], 1)), (round(b[0], 1), round(b[1], 1))])
    return (net, tuple(p[0]), tuple(p[1]))


rows = T.load_rows("runs/builder/e167/rows")
X = T.feature_matrix(rows)
y = np.array([1 if r["label"] == "open_via" else 0 for r in rows])
pred = {s: T.fit_torch(X, y, 16, s) for s in (0, 1, 2)}
res = {}
for short, name in BOARDS.items():
    ap = json.load(open(root / f"runs/autopsy/fr-keepout@v40-e14-c2/dev-v2-rs2/{name}.json"))
    bi = D.A.parse_board(root / ap["input"])
    seg = D.A.ratsnest(bi, max_pads=5000)
    cand = {}
    for s in seg:
        cand[key(bi["nets"][s[4]], s[:2], s[2:4])] = (s[:2], s[2:4], bi["nets"][s[4]])
    oracle = [o for o in ap["list"] if o["class"] == "via"]
    for o in oracle:
        cand.setdefault(key(o["net"], o["a"], o["b"]), (o["a"], o["b"], o["net"]))
    keys = list(cand)
    segs = [[*cand[k][0], *cand[k][1], hash(cand[k][2]) & 0xffff] for k in keys]
    fe = D.feats(bi, segs, bi["bbox"])
    for f in fe:
        f.update(layers=len(bi["layers"]), board_conns=len(seg))
    sc = np.mean([pred[s](T.feature_matrix(fe)) for s in pred], axis=0)
    K = len(oracle)
    top = np.argsort(-sc, kind="mergesort")[:K]
    mconn = [keys[i] for i in top]
    onets = sorted({o["net"] for o in oracle})
    mnets = sorted({k[0] for k in mconn})
    okeys = {key(o["net"], o["a"], o["b"]) for o in oracle}
    (OUT / f"{short}_O_nets.txt").write_text("\n".join(onets) + "\n")
    (OUT / f"{short}_M_nets.txt").write_text("\n".join(mnets) + "\n")
    res[short] = dict(board=name, opens=ap["opens"], K=K, O_nets=len(onets), M_nets=len(mnets),
                      M_hits=len(okeys & set(mconn)), net_overlap=len(set(onets) & set(mnets)))
    print(short, res[short])
(OUT / "lists.json").write_text(json.dumps(res, indent=1))
