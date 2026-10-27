"""E183: why the via predictor misses Aleste's via opens. Writes runs/builder/e183/aleste.json, prints <=20 lines."""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import e167_data as D
import e167_train as T
root = D.root
NAME = "pcbench__Aleste-520EX_aleste"
RUNS = ["c1", "c2", "c3"]


def key(net, a, b):
    return (net,) + tuple(sorted([(round(a[0], 1), round(a[1], 1)), (round(b[0], 1), round(b[1], 1))]))


rows = T.load_rows("runs/builder/e167/rows")
X = T.feature_matrix(rows)
y = np.array([1 if r["label"] == "open_via" else 0 for r in rows])
pred = [T.fit_torch(X, y, 16, s) for s in (0, 1, 2)]
ap = {r: json.load(open(root / f"runs/autopsy/fr-keepout@v40-e13-{r}/dev-v2-rs2/{NAME}.json")) for r in RUNS}
inp = root / ap["c3"]["input"]
bi = D.A.parse_board(inp)
seg = D.A.ratsnest(bi, max_pads=5000)
cand = {key(bi["nets"][s[4]], s[:2], s[2:4]): (s[:2], s[2:4], bi["nets"][s[4]]) for s in seg}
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
    f.update(layers=len(bi["layers"]), board_conns=len(seg))
Xb = T.feature_matrix(fe)
mlp = np.mean([p(Xb) for p in pred], axis=0)
base = T.baseline_score(fe)
pos = np.array([1 if k in vias["c3"] else 0 for k in keys])
n = len(keys)


def rec(yv, s, k):
    idx = np.argsort(-s, kind="mergesort")[:k]
    return float(yv[idx].sum() / max(1, yv.sum()))


cut10 = int(np.ceil(0.1 * n))
dpath = Path(ap["c3"]["designer_board"]) if "designer_board" in ap["c3"] and isinstance(ap["c3"]["designer_board"], str) else None
dpath = Path(ap["c3"]["designer"]) if dpath is None else dpath
db = D.A.parse_board(dpath if dpath.is_absolute() else root / dpath)
rid = {nm: i for i, nm in enumerate(db["nets"])}
pidx = {}
for p in db["pads"]:
    if p[7]:
        pidx.setdefault((p[7], round(p[0], 2), round(p[1], 2)), p)
dl = np.full(n, -1)
nl = len(db["layers"])
for i, k in enumerate(keys):
    a, b, net = cand[k]
    rn = rid.get(net)
    if rn is None:
        continue
    pa = pidx.get((rn, round(a[0], 2), round(a[1], 2)))
    pb = pidx.get((rn, round(b[0], 2), round(b[1], 2)))
    if not (pa and pb) or not D.joined(db, rn, pa, pb):
        continue
    dl[i] = 0 if any(D.joined(db, rn, pa, pb, l) for l in range(nl)) else 1
dpos = (dl == 1).astype(int)
bus = set(nm for b in ap["c3"]["via_plan"]["top_bundles"] for nm in b["nets"])


def typ(k, f):
    net = cand[k][2]
    if re.search(r"gnd|vcc|vdd|vss|^\+?\d|5v|3v3|vbat|pwr", net, re.I):
        return "power"
    if net in bus:
        return "bus"
    if f["len"] < 4 and max(f["dens0"], f["dens1"]) >= 4:
        return "fanout"
    return "other"


types = [typ(k, f) for k, f in zip(keys, fe)]
top = np.zeros(n, bool)
top[np.argsort(-mlp, kind="mergesort")[:cut10]] = True
split = {}
for t in ["power", "bus", "fanout", "other"]:
    split[t] = {"pos": sum(1 for i in range(n) if pos[i] and types[i] == t),
                "missed": sum(1 for i in range(n) if pos[i] and not top[i] and types[i] == t)}
rng = {}
for fk in T.FEATS:
    tv = np.array([float(r.get(fk, 0) or 0) for r in rows])
    av = np.array([float(f.get(fk, 0) or 0) for f in fe])
    rng[fk] = {"outside": round(float(((av < tv.min()) | (av > tv.max())).mean()), 3),
               "out_p1_99": round(float(((av < np.percentile(tv, 1)) | (av > np.percentile(tv, 99))).mean()), 3)}
r = subprocess.run(["uv", "run", "python", "tools/autopsy.py", "partial", str(root / ap["c3"]["routed"]), "--input", str(inp)],
                   capture_output=True, text=True, cwd=root)
pt = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-200:]
known = dl >= 0
out = {"conns": n, "via_opens_c3": int(pos.sum()), "cut10pct": cut10,
       "recall_mlp": {"top10pct": rec(pos, mlp, cut10), "top50": rec(pos, mlp, 50), "topN": rec(pos, mlp, int(pos.sum()))},
       "recall_base": {"top10pct": rec(pos, base, cut10), "top50": rec(pos, base, 50), "topN": rec(pos, base, int(pos.sum()))},
       "auc": {"mlp": T.auc(pos, mlp), "base": T.auc(pos, base)},
       "type_split": split, "range": rng,
       "designer": {"known": int(known.sum()), "layer_changes": int(dpos.sum()),
                    "recall_mlp_top10pct": rec(dpos, mlp, cut10), "recall_mlp_topN": rec(dpos, mlp, int(dpos.sum())),
                    "auc": T.auc(dpos[known], mlp[known]), "overlap_with_autopsy_pos": int((dpos & pos).sum())},
       "partial": pt}
Path("runs/builder/e183").mkdir(parents=True, exist_ok=True)
Path("runs/builder/e183/aleste.json").write_text(json.dumps(out, indent=1))
print("conns", n, "viaopens", int(pos.sum()), "cut", cut10)
print("recall mlp", out["recall_mlp"], "base", out["recall_base"])
print("auc", out["auc"])
print("types", split)
print("range outside p1-99:", {k: v["out_p1_99"] for k, v in rng.items() if v["out_p1_99"] > 0.05})
print("designer", out["designer"])
print("partial", pt)
