"""E145 step 5: per-net table for the learned side-by-side bundle finder. Universe = nets of part-pair groups (net-level, 2+
signals, rows split) as in e144_label. Features from the unrouted board only; label (side by side on one layer in the
designer's copper) from runs/fixtures/<board>/raw.kicad_pcb when it exists.
usage: e145_btable.py workers [names...]  -> runs/builder/e145/btable.jsonl (corpus) or btable_dev.jsonl (names given)"""
import json, math, sys, time, collections
from multiprocessing import Pool
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import e144_bundles as B
import e144_label as L
A = B.A
ROOT = Path.home() / "pcb-data/pcbench"
OUT = Path("runs/builder/e145")


def med_pitch(pts):
    if len(pts) < 2:
        return 0.0
    xs = sorted(pts)
    ys = sorted(pts, key=lambda p: p[1])
    ax = xs if (xs[-1][0] - xs[0][0]) >= (ys[-1][1] - ys[0][1]) else ys
    k = 0 if ax is xs else 1
    d = [abs(ax[i + 1][k] - ax[i][k]) for i in range(len(ax) - 1)]
    d = [v for v in d if v > 1e-3]
    return float(np.median(d)) if d else 0.0


def ext(pts):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return math.hypot(max(xs) - min(xs), max(ys) - min(ys))


def cross_count(lines):
    n = len(lines)
    if n < 2 or n > 3000:
        return None
    a = np.array([l[:4] for l in lines]); g = np.array([l[4] for l in lines]); cnt = np.zeros(n)
    for i in range(n):
        x1, y1, x2, y2 = a[i]
        d1 = (x2 - x1) * (a[:, 1] - y1) - (y2 - y1) * (a[:, 0] - x1)
        d2 = (x2 - x1) * (a[:, 3] - y1) - (y2 - y1) * (a[:, 2] - x1)
        e1 = (a[:, 2] - a[:, 0]) * (y1 - a[:, 1]) - (a[:, 3] - a[:, 1]) * (x1 - a[:, 0])
        e2 = (a[:, 2] - a[:, 0]) * (y2 - a[:, 1]) - (a[:, 3] - a[:, 1]) * (x2 - a[:, 0])
        cnt[i] = int(((d1 * d2 < 0) & (e1 * e2 < 0) & (g != g[i])).sum())
    return cnt


def one_board(name):
    short = name
    inp = ROOT / short / "unrouted.kicad_pcb"
    raw = Path("runs/fixtures") / short / "raw.kicad_pcb"
    try:
        bi = A.parse_board(inp)
        own = A._pad_owners(str(inp))
        npads = collections.Counter()
        for lst in own.values():
            for it in lst:
                npads[it[2]] += 1
        bund = B._net_bundles(bi, own, npads, True, 6)
        seg = A.ratsnest(bi, max_pads=5000)
        rows3, _, _ = B.find_bundles(inp, min_n=3, split_rows=True)
        rowsold, segold, biold = B.find_bundles(inp, min_n=3, through=False, split_rows=False, level="mst")
        d = A.parse_board(raw) if raw.exists() else None
    except Exception as e:   # noqa
        return {"board": name, "error": str(e)[:80]}
    nets = bi["nets"]; nl = len(bi["layers"]); last = nl - 1
    pred_new = {nets[i] for r in rows3 for i in r["items"]}
    pred_old = {biold["nets"][segold[i][4]] for r in rowsold for i in r["items"]}
    planes = set()
    if d:
        for v in A._planes(d).values():
            planes |= set(v)
    padsof = collections.defaultdict(list)
    for p in bi["pads"]:
        if p[7]:
            padsof[p[7]].append(p)
    # build groups
    groups = []   # (key, g)
    for key, items in bund.items():
        items = list(dict.fromkeys(items))
        gs = [items]
        if len(items) >= 2:
            gs = B._split(items)
            if len(items) >= 3 and sum(len(g) for g in gs if len(g) >= 3) < len(items):
                gs = [items]
        for g in gs:
            if len(g) >= 2:
                groups.append((key, g, len(items)))
    lines = []
    for gi, (key, g, tot) in enumerate(groups):
        for e in g:
            lines.append((e[1][0], e[1][1], e[2][0], e[2][1], gi))
    cc = cross_count(lines)
    # label machinery
    if d:
        one = A._one_layer_nets(d) or set()
        P = L.pts_of(d)
        grid = {}

        def cells(n, l):
            k = (n, l)
            if k not in grid:
                g_ = collections.defaultdict(list)
                for p in P[n][l]:
                    g_[(int(p[0]), int(p[1]))].append(p)
                grid[k] = g_
            return grid[k]

        def near(g_, p):
            cx, cy = int(p[0]), int(p[1])
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    for q in g_.get((cx + i, cy + j), ()):
                        if (q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2 <= 1.0:
                            return True
            return False
    out = []; seen = set(); li = 0
    for gi, (key, g, tot) in enumerate(groups):
        n = len(g)
        ax = sum(e[1][0] for e in g) / n; ay = sum(e[1][1] for e in g) / n
        bx = sum(e[2][0] for e in g) / n; by = sum(e[2][1] for e in g) / n
        dx, dy = bx - ax, by - ay; Ln = math.hypot(dx, dy)
        if Ln < 1e-6:
            continue
        px, py = -dy / Ln, dx / Ln
        oa = sorted(range(n), key=lambda k: g[k][1][0] * px + g[k][1][1] * py)
        ob = sorted(range(n), key=lambda k: g[k][2][0] * px + g[k][2][1] * py)
        ra = {k: r for r, k in enumerate(oa)}; rb = {k: r for r, k in enumerate(ob)}
        keep = set(oa[p] for p in A._lis([rb[k] for k in oa]))
        A_pts = [e[1] for e in g]; B_pts = [e[2] for e in g]
        pa, pb = med_pitch(A_pts), med_pitch(B_pts)
        ea, eb = ext(A_pts), ext(B_pts)
        allp = [p for e in g for p in padsof[e[0]]]
        for k, e in enumerate(g):
            ni = e[0]; nm = nets[ni]
            if nm in seen:
                continue
            seen.add(nm)
            ps = padsof[ni]
            top = sum(1 for p in ps if p[6] & 1) / len(ps); bot = sum(1 for p in ps if (p[6] >> last) & 1) / len(ps)
            th = sum(1 for p in ps if p[8] > 0) / len(ps)
            gtop = all(p[6] & 1 for p in allp); gbot = all((p[6] >> last) & 1 for p in allp)
            lab = None
            if d:
                lab = False
                if nm in one and nm in P and len(P[nm]) == 1:
                    l = next(iter(P[nm])); pn = P[nm][l]
                    for gi2, e2 in enumerate(g):
                        m = nets[e2[0]]
                        if m == nm or m not in one or m not in P or set(P[m]) != {l}:
                            continue
                        if pn and sum(near(cells(m, l), p) for p in pn) >= 0.5 * len(pn):
                            lab = True; break
            out.append({"board": name, "net": nm, "label": lab, "plane": nm in planes, "n": n, "tot_pair": tot,
                        "kept_frac": len(keep) / n, "in_keep": k in keep, "rank_disp": abs(ra[k] - rb[k]) / max(n - 1, 1),
                        "pitch_a": pa, "pitch_b": pb, "pitch_ratio": (min(pa, pb) / max(pa, pb)) if max(pa, pb) > 0 else 0.0,
                        "len": Ln, "ext_a": ea, "ext_b": eb, "ext_ratio": (min(ea, eb) / max(ea, eb)) if max(ea, eb) > 0 else 0.0,
                        "ext_over_len": max(ea, eb) / Ln, "dens_a": (n - 1) * pa / ea if ea > 0 else 0.0,
                        "dens_b": (n - 1) * pb / eb if eb > 0 else 0.0,
                        "pads": len(ps), "pads_top": top, "pads_bot": bot, "th": th, "gtop": gtop, "gbot": gbot,
                        "through": bool(e[3]), "cross": None if cc is None else float(cc[li + k]),
                        "layers": nl, "conns": len(seg), "old": nm in pred_old, "new": nm in pred_new,
                        "pair": f"{key[0]}|{key[1]}"})
        li += n
    return {"board": name, "rows": out}


if __name__ == "__main__":
    w = int(sys.argv[1]); names = sys.argv[2:]
    if names:
        dest = OUT / "btable_dev.jsonl"
    else:
        split = json.load(open("runs/builder/e076/splits.json"))
        ok = set(split["train"]) | set(split["val"]) | set(split["test"])
        names = [fx.name for fx in sorted(Path("runs/fixtures").iterdir())
                 if (fx / "raw.kicad_pcb").exists() and (ROOT / fx.name / "unrouted.kicad_pcb").exists() and fx.name in ok]
        dest = OUT / "btable.jsonl"
    t0 = time.time()
    with Pool(w) as p:
        res = p.map(one_board, names, chunksize=2)
    err = [r for r in res if "error" in r]
    with open(dest, "w") as f:
        for r in res:
            for row in r.get("rows", []):
                f.write(json.dumps(row) + "\n")
    print(json.dumps({"boards": len(res), "errors": len(err), "first_err": err[:2], "s": round(time.time() - t0)}))
