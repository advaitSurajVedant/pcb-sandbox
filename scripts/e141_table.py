"""E141 step 1: blocker table from stored autopsies + plain crossing-count baseline. Informational."""
import glob, json, importlib.util, math, os, sys, zlib
from collections import defaultdict
import numpy as np

spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
ap = importlib.util.module_from_spec(spec); spec.loader.exec_module(ap)

runs = defaultdict(list)  # board -> [autopsy dict]
for f in sorted(glob.glob("runs/autopsy/*/*/*.json")):
    try:
        d = json.load(open(f))
    except Exception:
        continue
    if isinstance(d.get("list"), list):
        runs[os.path.basename(f)[:-5]].append(d)


def mst(pts):
    n = len(pts)
    if n < 2:
        return []
    used = [0]; best = {i: (math.dist(pts[0], pts[i]), 0) for i in range(1, n)}; out = []
    while best:
        j = min(best, key=lambda k: best[k][0]); _, i = best.pop(j); out.append((pts[i], pts[j])); used.append(j)
        for k in best:
            dd = math.dist(pts[j], pts[k])
            if dd < best[k][0]:
                best[k] = (dd, j)
    return out


def cross_counts(edges):  # edges: list of (net, a, b) -> per-net crossings with other nets
    A = np.array([[e[1][0], e[1][1], e[2][0], e[2][1]] for e in edges]); nets = [e[0] for e in edges]
    cnt = defaultdict(int)
    for i in range(len(edges)):
        x1, y1, x2, y2 = A[i]
        def orient(ax, ay, bx, by, cx, cy):
            return np.sign((bx - ax) * (cy - ay) - (by - ay) * (cx - ax))
        o1 = orient(x1, y1, x2, y2, A[:, 0], A[:, 1]); o2 = orient(x1, y1, x2, y2, A[:, 2], A[:, 3])
        o3 = orient(A[:, 0], A[:, 1], A[:, 2], A[:, 3], x1, y1); o4 = orient(A[:, 0], A[:, 1], A[:, 2], A[:, 3], x2, y2)
        hit = np.nonzero((o1 * o2 < 0) & (o3 * o4 < 0))[0]
        for j in hit:
            if nets[j] != nets[i]:
                cnt[nets[i]] += 1
    return cnt


def spearman(x, y):
    if len(x) < 3:
        return None
    rx = np.argsort(np.argsort(np.array(x, float), kind="stable")); ry = np.argsort(np.argsort(np.array(y, float), kind="stable"))
    # average ranks for ties
    def avg(v):
        v = np.array(v, float); order = np.argsort(v, kind="stable"); r = np.empty(len(v)); i = 0
        while i < len(v):
            j = i
            while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
                j += 1
            r[order[i:j + 1]] = (i + j) / 2; i = j + 1
        return r
    a, b = avg(x), avg(y)
    if a.std() == 0 or b.std() == 0:
        return None
    return float(np.corrcoef(a, b)[0, 1])


rows = []; boards = {}
for bname, ds in runs.items():
    blocked = [d for d in ds if any(o.get("class") == "wires" for o in d["list"])]
    if not blocked:
        continue
    inp = next((d["input"] for d in ds if os.path.exists(d["input"])), None)
    if not inp:
        continue
    b = ap.parse_board(inp)
    bynet = defaultdict(list)
    for p in b["pads"]:
        if p[7]:
            bynet[b["nets"][p[7]]].append((p[0], p[1]))
    edges = []; feat = {}
    for n, pts in bynet.items():
        m = mst(pts) if len(pts) <= 400 else []
        edges += [(n, a, c) for a, c in m]
        feat[n] = {"pads": len(pts), "len": sum(math.dist(a, c) for a, c in m)}
    cc = cross_counts(edges) if len(edges) < 6000 else {}
    lab = defaultdict(list)
    for d in blocked:
        c = defaultdict(int)
        for o in d["list"]:
            if o.get("class") == "wires":
                for n in set(o.get("blockers", [])):
                    c[n] += 1
        for n in bynet:
            lab[n].append(c.get(n, 0))
    boards[bname] = {"runs": len(ds), "blocked_runs": len(blocked), "nets": len(bynet), "layers": len(b["layers"]), "edges": len(edges)}
    for n in bynet:
        rows.append({"board": bname, "net": n, "pads": feat[n]["pads"], "len_mm": round(feat[n]["len"], 2),
                     "cross": cc.get(n, 0), "layers": len(b["layers"]), "label": float(np.mean(lab[n])),
                     "label_runs": lab[n]})

os.makedirs("runs/builder/e141", exist_ok=True)
json.dump(rows, open("runs/builder/e141/table.json", "w"))

test = {b for b in boards if zlib.crc32(b.encode()) % 3 == 0}
by = defaultdict(list)
for r in rows:
    by[r["board"]].append(r)
res = {}
for b, rs in by.items():
    pos = [r for r in rs if r["label"] > 0]
    sp = spearman([r["cross"] for r in rs], [r["label"] for r in rs])
    top = sorted(rs, key=lambda r: -r["label"])[:10]
    pred = {r["net"] for r in sorted(rs, key=lambda r: -r["cross"])[:10]}
    rec = len([r for r in top if r["net"] in pred]) / max(1, len(top))
    res[b] = {"spearman": sp, "top10_recall": rec, "blocker_nets": len(pos), "test": b in test}
def agg(sel):
    sps = [v["spearman"] for k, v in res.items() if sel(k) and v["spearman"] is not None]
    rcs = [v["top10_recall"] for k, v in res.items() if sel(k)]
    return {"boards": len([k for k in res if sel(k)]), "spearman_mean": round(float(np.mean(sps)), 3) if sps else None,
            "top10_recall_mean": round(float(np.mean(rcs)), 3) if rcs else None}
labs = np.array([r["label"] for r in rows])
out = {"autopsy_files": sum(len(v) for v in runs.values()), "boards_with_blocked_opens": len(boards), "rows": len(rows),
       "rows_label_gt0": int((labs > 0).sum()), "label_max": float(labs.max()), "label_mean": round(float(labs.mean()), 3),
       "gate_8_boards": len(boards) >= 8, "baseline_all": agg(lambda k: True), "baseline_heldout": agg(lambda k: k in test),
       "baseline_train": agg(lambda k: k not in test), "per_board": res, "boards": boards,
       "repeats": {b: v["blocked_runs"] for b, v in boards.items()}}
json.dump(out, open("runs/builder/e141/s1.json", "w"), indent=1)
print(json.dumps({k: v for k, v in out.items() if k not in ("per_board", "boards", "repeats")}))
