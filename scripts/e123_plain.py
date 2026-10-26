"""E123 step 4 (measure only): rank of the designer's via spot under plain rules; rerun the misses with every via spot
and a doubled box. Same episodes / miss list as scripts/e123_walk.py. No router default changes: the arms are a local copy
of Episode.candidates with switches (all_sites: no 0.25 mm thinning, tries cap ALLTRIES; box: band and margins x2).
usage: uv run python scripts/e123_plain.py run [workers=24] [cap_s=420]   |   agg  (writes runs/builder/e123/plain.json)
"""
import json
import math
import os
import re
import sys
import tempfile
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, ".")
sys.path.insert(0, "tools")
sys.path.insert(0, "scripts")
import e123_miss as M  # noqa: E402
import e123_walk as W  # noqa: E402
import e122_gate as X  # noqa: E402
from router.learn.restore import env as E  # noqa: E402
from router.finish import grouped_vias as G  # noqa: E402

OUT = Path("runs/builder/e123")
ALLTRIES = 300
CTL = 6
ARMS = {"base": (False, 1.0), "sites": (True, 1.0), "box": (False, 2.0), "both": (True, 2.0)}


def free_cells(F, k, p, q, band):
    g = F.g
    x0, x1 = min(p[0], q[0]) - band, max(p[0], q[0]) + band
    y0, y1 = min(p[1], q[1]) - band, max(p[1], q[1]) + band
    (cy0, cx0), (cy1, cx1) = g.cell(x0, y0), g.cell(x1, y1)
    ys, xs = np.nonzero(F.free_via_cells(k, (cy0, cy1, cx0, cx1)))
    X_ = g.x0 + (xs + cx0) * g.g
    Y_ = g.y0 + (ys + cy0) * g.g
    L = math.hypot(q[0] - p[0], q[1] - p[1]) or 1e-9
    ux, uy = (q[0] - p[0]) / L, (q[1] - p[1]) / L
    t = (X_ - p[0]) * ux + (Y_ - p[1]) * uy
    d = np.abs(-(X_ - p[0]) * uy + (Y_ - p[1]) * ux)
    sel = (d <= band) & (t >= -band) & (t <= L + band)
    return X_[sel], Y_[sel], d[sel]


def all_sites(F, k, p, q, band, near=None):
    X_, Y_, _ = free_cells(F, k, p, q, band)
    if near is not None:
        s = np.hypot(X_ - near[0][0], Y_ - near[0][1]) <= near[1]
        X_, Y_ = X_[s], Y_[s]
    L = math.hypot(q[0] - p[0], q[1] - p[1])
    sc = np.hypot(X_ - p[0], Y_ - p[1]) + np.hypot(X_ - q[0], Y_ - q[1])
    o = np.argsort(sc)
    return [(float(sc[i] - L), float(X_[i]), float(Y_[i])) for i in o]


def cand(ep, c, every, mult, maxn=E.MAXC):
    """Local copy of Episode.candidates with the two switches."""
    F, out, seen = ep.F, [], set()
    band = G._band(c) * mult
    margin = max(9.0, band) if mult == 1.0 else max(9.0, band) * mult
    pm = 9.0 * mult

    def add(pieces, vias, how):
        ln = sum(math.hypot(p[i + 1][0] - p[i][0], p[i + 1][1] - p[i][1]) for _, p in pieces for i in range(len(p) - 1))
        key = (tuple(L for L, _ in pieces), tuple((round(x, 1), round(y, 1)) for x, y in vias))
        if key in seen:
            return
        seen.add(key)
        out.append({"pieces": pieces, "vias": list(vias), "how": how, "len": ln, "cost": ln + E.VIA_MM * len(vias),
                    "layers": [L for L, _ in pieces]})

    for L in [L for L in c.la if L in c.lb]:
        r = F.route(c.k, L, c.a, c.b, margin=margin)
        if r:
            add([(L, r)], [], "one-layer")
            r2 = E.route_weighted(F, c.k, L, c.a, c.b, margin=margin)
            if r2:
                add([(L, r2)], [], "one-layer-halo")
    for plan in G.plan_options(c, F.nl):
        if len(out) >= maxn:
            break
        got = 0
        if len(plan) == 2:
            sites = all_sites(F, c.k, c.a, c.b, band) if every else G.candidates(F, c.k, c.a, c.b, band, 40)
            tries, cap = 0, (ALLTRIES if every else G.TRIES)
            for sc, x, y in sites:
                if tries >= cap or got >= 3 or len(out) >= maxn:
                    break
                tries += 1
                pcs = G._try_plan(F, c, plan, [(x, y)], margin=pm)
                if pcs:
                    add(pcs, [(x, y)], "via")
                    got += 1
        else:
            r = max(3.0, min(8.0, c.len * 0.3)) * mult
            if every:
                c1 = all_sites(F, c.k, c.a, c.b, band, near=(c.a, r))[:40]
                c2 = all_sites(F, c.k, c.a, c.b, band, near=(c.b, r))[:40]
            else:
                c1 = G.candidates(F, c.k, c.a, c.b, band, 8, near=(c.a, r))
                c2 = G.candidates(F, c.k, c.a, c.b, band, 8, near=(c.b, r))
            combos = sorted(((s1[0] + s2[0], s1, s2) for s1 in c1 for s2 in c2
                             if math.hypot(s1[1] - s2[1], s1[2] - s2[2]) >= ep.sp), key=lambda t: t[0])
            tries, cap = 0, (ALLTRIES if every else 8)
            for _, s1, s2 in combos:
                if tries >= cap or got >= 2 or len(out) >= maxn:
                    break
                tries += 1
                pcs = G._try_plan(F, c, plan, [(s1[1], s1[2]), (s2[1], s2[2])], margin=pm)
                if pcs:
                    add(pcs, [(s1[1], s1[2]), (s2[1], s2[2])], "via2")
                    got += 1
    out.sort(key=lambda d: d["cost"])
    return out[:maxn]


def timed(ep, c, arm):
    every, mult = ARMS[arm]
    M._HQ.n = 0
    t = time.time()
    cs = cand(ep, c, every, mult)
    return {"found": bool(cs), "pops": M._HQ.n, "s": round(time.time() - t, 3),
            "best_cost": round(cs[0]["cost"], 2) if cs else None}


def rank_info(ep, c, v):
    """Rank of the designer's via cell (1-based) among free via cells in the base box under rules a and b."""
    F, g = ep.F, ep.F.g
    band = G._band(c)
    X_, Y_, d = free_cells(F, c.k, c.a, c.b, band)
    n = len(X_)
    if n == 0:
        return {"n_free": 0}
    dd = np.hypot(X_ - v[0], Y_ - v[1])
    j = int(np.argmin(dd))
    if dd[j] > g.g * 1.01:
        return {"n_free": n, "designer_cell_free": False}
    ra = d
    rb = np.minimum(np.hypot(X_ - c.a[0], Y_ - c.a[1]), np.hypot(X_ - c.b[0], Y_ - c.b[1]))
    return {"n_free": n, "designer_cell_free": True, "rank_a": int((ra < ra[j]).sum()) + 1,
            "rank_b": int((rb < rb[j]).sum()) + 1}


def work(args):
    bid, cap = args
    t0 = time.time()
    res = {"board": bid, "rows": [], "ctl": []}
    try:
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as td:
            ep = E.Episode(bid, td, window=20.0)
            if len(ep.conns) < 4:
                res["skip"] = "few conns"
                return res
            n = nc = 0
            for c in ep.conns:
                if time.time() - t0 > cap:
                    res["cut"] = True
                    break
                cs = ep.candidates(c)
                if cs:
                    if nc < X.MAXREPLAY and nc < CTL:
                        path = X.designer_path(ep.design_b, c.k, c.a, c.b, None)
                        if path:
                            nc += 1
                            b0 = timed(ep, c, "base")
                            b1 = timed(ep, c, "both")
                            res["ctl"].append({"base": b0, "both": b1})
                    ep.commit(c, cs[0])
                    continue
                if n >= X.MAXREPLAY:
                    continue
                n += 1
                path = X.designer_path(ep.design_b, c.k, c.a, c.b, None)
                if not path:
                    continue
                w = max([q[4] for q in path if q[0] == "seg"] or [ep.w])
                kind = X.replay(ep, c, path, X.make_grids(ep, w))
                if kind not in ("pass", "grid snap"):
                    continue
                first, det = W.walk(ep, c, path)
                row = {"kind": kind, "first": first, "dvias": sum(1 for s in path if s[0] == "via"),
                       "len": round(c.len, 2)}
                seq, vias = M.layer_seq(path)
                if len(vias) == 1:
                    row["rank"] = rank_info(ep, c, vias[0])
                row["arms"] = {a: timed(ep, c, a) for a in ARMS}
                res["rows"].append(row)
    except Exception as e:  # noqa: BLE001
        import traceback
        res["error"] = repr(e)[:300] + traceback.format_exc()[-300:]
    res["seconds"] = round(time.time() - t0, 1)
    (OUT / "plain_boards").mkdir(parents=True, exist_ok=True)
    (OUT / "plain_boards" / (re.sub(r"[^\w.-]", "_", bid) + ".json")).write_text(json.dumps(res, default=str))
    return res


def run():
    wk = int(sys.argv[2]) if len(sys.argv) > 2 else 24
    cap = float(sys.argv[3]) if len(sys.argv) > 3 else 420.0
    with Pool(wk, maxtasksperchild=1) as pool:
        for r in pool.imap_unordered(work, [(b, cap) for b in M.boards()]):
            print(r["board"][:40], len(r["rows"]), len(r["ctl"]), r.get("error", "")[:100], r.get("seconds"), flush=True)


def med(v):
    v = sorted(v)
    return v[len(v) // 2] if v else None


def agg():
    rows, ctl = [], []
    for p in sorted((OUT / "plain_boards").glob("*.json")):
        w = json.load(open(p))
        rows += w.get("rows", [])
        ctl += w.get("ctl", [])
    out = {"n_rows": len(rows)}
    vs = [r for r in rows if r["first"] == "via site not offered"]
    one = [r for r in vs if "rank" in r]
    ok = [r for r in one if r["rank"].get("designer_cell_free")]
    out["via_misses"] = {"n": len(vs), "one_via": len(one), "two_via": len(vs) - len(one), "cell_free": len(ok),
                         "median_n_free": med([r["rank"]["n_free"] for r in one if r["rank"].get("n_free")])}
    for rule in ("rank_a", "rank_b"):
        v = [r["rank"][rule] for r in ok]
        out["via_misses"][rule] = {"median": med(v), "le40": sum(1 for x in v if x <= 40), "le200": sum(1 for x in v if x <= 200),
                                   "n": len(v)}
    box = [r for r in rows if r["first"] == "outside band"]
    out["box_misses_n"] = len(box)

    def arm_sum(rs):
        d = {"n": len(rs)}
        for a in ARMS:
            f = [r["arms"][a] for r in rs]
            d[a] = {"found": sum(1 for x in f if x["found"]), "median_pops": med([x["pops"] for x in f]),
                    "median_s": med([x["s"] for x in f]), "mean_pops": round(sum(x["pops"] for x in f) / max(1, len(f)))}
        return d
    out["arms_all125"] = arm_sum(rows)
    out["arms_via51"] = arm_sum(vs)
    out["arms_box35"] = arm_sum(box)
    bp = sum(r["arms"]["base"]["pops"] for r in rows) or 1
    out["pops_ratio_both_vs_base_total"] = round(sum(r["arms"]["both"]["pops"] for r in rows) / bp, 2)
    out["pops_ratio_both_vs_base_median"] = round(med([r["arms"]["both"]["pops"] / max(1, r["arms"]["base"]["pops"]) for r in rows]), 2)
    out["share_both_found"] = round(out["arms_all125"]["both"]["found"] / max(1, len(rows)), 3)
    lost = [c for c in ctl if c["base"]["found"] and not c["both"]["found"]]
    out["control"] = {"n": len(ctl), "lost_by_both": len(lost),
                      "pops_ratio_total": round(sum(c["both"]["pops"] for c in ctl) / max(1, sum(c["base"]["pops"] for c in ctl)), 2),
                      "median_ratio": round(med([c["both"]["pops"] / max(1, c["base"]["pops"]) for c in ctl]) or 0, 2),
                      "cost_worse": sum(1 for c in ctl if c["both"]["best_cost"] and c["base"]["best_cost"] and c["both"]["best_cost"] > c["base"]["best_cost"] + 1e-6)}
    json.dump(out, open(OUT / "plain.json", "w"), indent=1)
    print(json.dumps(out)[:1900])


if __name__ == "__main__":
    (agg if sys.argv[1:2] == ["agg"] else run)()
