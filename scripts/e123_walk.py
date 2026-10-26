"""E123 step 2 (diagnose): walk each missed designer path through the candidate search; name the FIRST check that drops it.

Same episodes and miss list as scripts/e123_miss.py (window=20.0, first 14 replays per board). For every replayed miss of
kind 'pass' or 'grid snap' (and, as a control, up to CTL connections per board that the search DID find), the designer's
path is checked in this order and the first failing check is recorded:
  1 outside band         a designer track point / via lies outside the search box (route margin, via band)
  2 plan not offered     the designer's layer sequence is not in plan_options (or it has more than 2 vias)
  3 via site not offered a designer via has no candidate site within one grid pitch among those searched and tried
  4 grid blocks legal    cells on the designer path are blocked on the finisher's grid (kind and longest run recorded)
  5 pad entry closed     path cells in the 3x3 ring at a pad centre that route() does not open (-1 cells)
  6 search order         nothing above drops it (nodes expanded recorded)
usage: uv run python scripts/e123_walk.py run [shard=0/1] [workers=24] [cap_s=300]
       uv run python scripts/e123_walk.py agg      (writes runs/builder/e123/walk.json)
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

sys.path.insert(0, ".")
sys.path.insert(0, "tools")
sys.path.insert(0, "scripts")
import e123_miss as M  # noqa: E402  (patches G.heapq with a pop counter)
import e122_gate as X  # noqa: E402
from router.learn.restore import env as E  # noqa: E402
from router.finish import grouped_vias as G  # noqa: E402

OUT = Path("runs/builder/e123")
CTL = 6
REASONS = ["outside band", "plan not offered", "via site not offered", "grid blocks legal copper", "pad entry closed",
           "search order"]


def blocker_kind(ep, L, cy, cx):
    g = ep.F.g
    if g.pads[L][cy, cx] != 0:
        return "pad"
    x, y = g.x0 + cx * g.g, g.y0 + cy * g.g
    rt = ep.F.rt + g.g
    for t in ep.b["tracks"]:
        if t[5] == L and M.seg_dist(x, y, t) < t[4] / 2 + rt:
            return "track"
    for v in ep.b["vias"]:
        if v[5] & (1 << L) and math.hypot(x - v[0], y - v[1]) < v[2] / 2 + rt:
            return "via"
    return "zone/edge"


def in_box(pt, p, q, m):
    return min(p[0], q[0]) - m <= pt[0] <= max(p[0], q[0]) + m and min(p[1], q[1]) - m <= pt[1] <= max(p[1], q[1]) + m


def via_in_band(c, band, v):
    L = math.hypot(c.b[0] - c.a[0], c.b[1] - c.a[1]) or 1e-9
    ux, uy = (c.b[0] - c.a[0]) / L, (c.b[1] - c.a[1]) / L
    t = (v[0] - c.a[0]) * ux + (v[1] - c.a[1]) * uy
    d = abs(-(v[0] - c.a[0]) * uy + (v[1] - c.a[1]) * ux)
    return d <= band and -band <= t <= L + band


def walk(ep, c, path):
    F, g = ep.F, ep.F.g
    k = c.k
    ordered = list(reversed(path))
    seq, vias = M.layer_seq(path)
    nv = len(vias)
    band = G._band(c)
    pts = [c.a] + list(vias) + [c.b]
    # 1 outside band
    piece = 0
    for st in ordered:
        if st[0] == "via":
            piece += 1
            continue
        if piece > nv:
            break
        m = max(9.0, band) if nv == 0 else 9.0
        p, q = pts[piece], pts[piece + 1]
        for pt in (st[2], st[3]):
            if not in_box(pt, p, q, m):
                return "outside band", {"what": "track point", "nv": nv}
    for v in vias:
        if not via_in_band(c, band, v):
            return "outside band", {"what": "via", "nv": nv}
    # 2 plan
    common = [L for L in c.la if L in c.lb]
    if nv == 0:
        if not (len(seq) == 1 and seq[0] in common):
            return "plan not offered", {"nv": 0, "why": "layer not shared by both pads"}
    else:
        plans = G.plan_options(c, F.nl)
        if nv > 2 or len(seq) != nv + 1 or tuple(seq) not in plans:
            return "plan not offered", {"nv": nv, "seq": seq, "n_plans": len(plans)}
    # 3 via site
    pitch = g.g
    if nv == 1:
        v = vias[0]
        sites = G.candidates(F, k, c.a, c.b, band, 40)
        rank = next((i for i, s in enumerate(sites) if math.hypot(s[1] - v[0], s[2] - v[1]) <= pitch * 1.01), None)
        if rank is None or rank >= G.TRIES:
            allsites = G.candidates(F, k, c.a, c.b, band, 10 ** 6)
            r_all = next((i for i, s in enumerate(allsites) if math.hypot(s[1] - v[0], s[2] - v[1]) <= pitch * 1.01), None)
            cy, cx = g.cell(*v)
            return "via site not offered", {"nv": 1, "rank40": rank, "rank_all": r_all, "n_all": len(allsites),
                                            "cell_free": bool(g.vfull[cy, cx] in (0, k)),
                                            "why": "beyond tries" if rank is not None else
                                            ("thinned/limited" if r_all is not None else "no free site near it")}
    elif nv == 2:
        r = max(3.0, min(8.0, c.len * 0.3))
        c1 = G.candidates(F, k, c.a, c.b, band, 8, near=(c.a, r))
        c2 = G.candidates(F, k, c.a, c.b, band, 8, near=(c.b, r))
        i1 = next((i for i, s in enumerate(c1) if math.hypot(s[1] - vias[0][0], s[2] - vias[0][1]) <= pitch * 1.01), None)
        i2 = next((i for i, s in enumerate(c2) if math.hypot(s[1] - vias[1][0], s[2] - vias[1][1]) <= pitch * 1.01), None)
        if i1 is None or i2 is None:
            return "via site not offered", {"nv": 2, "r1": i1, "r2": i2, "n1": len(c1), "n2": len(c2)}
        combos = sorted(((s1[0] + s2[0], i, j) for i, s1 in enumerate(c1) for j, s2 in enumerate(c2)
                         if math.hypot(s1[1] - s2[1], s1[2] - s2[2]) >= ep.sp), key=lambda t: t[0])
        rk = next((n for n, (_, i, j) in enumerate(combos) if i == i1 and j == i2), None)
        if rk is None or rk >= 8:
            return "via site not offered", {"nv": 2, "combo_rank": rk, "why": "combo beyond 8 tries or too close"}
    # 4 grid blocks / 5 pad entry
    ra, rb = g.cell(*c.a), g.cell(*c.b)

    def ring(cy, cx):
        return any(abs(cy - y) <= 1 and abs(cx - x) <= 1 for y, x in (ra, rb))
    kinds, longest, run_cells, ring_closed = {}, 0, 0, 0
    for st in ordered:
        if st[0] == "seg":
            run = 0
            for (cy, cx) in X.cells_of(g, st[2], st[3]):
                v = g.full[st[1]][cy, cx]
                if v in (0, k):
                    run = 0
                    continue
                if ring(cy, cx):
                    if v == -1:
                        ring_closed += 1
                    continue
                run += 1
                longest = max(longest, run)
                if run_cells < 60:
                    bk = blocker_kind(ep, st[1], cy, cx)
                    kinds[bk] = kinds.get(bk, 0) + 1
                run_cells += 1
        else:
            cy, cx = g.cell(st[1], st[2])
            if g.vfull[cy, cx] not in (0, k):
                run_cells += 1
                kinds["via cell"] = kinds.get("via cell", 0) + 1
    if run_cells:
        return "grid blocks legal copper", {"blocked_cells": run_cells, "kinds": kinds,
                                            "longest_run_mm": round(longest * 0.5 * g.g, 2)}
    if ring_closed:
        return "pad entry closed", {"ring_cells": ring_closed}
    # 6 search order
    M._HQ.n = 0
    cs = ep.candidates(c)
    return "search order", {"pops": M._HQ.n, "found_on_rerun": bool(cs), "nv": nv}


def work(args):
    bid, cap = args
    t0 = time.time()
    res = {"board": bid, "rows": [], "ctl": []}
    try:
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as td:
            ep = E.Episode(bid, td, window=20.0)
            res["conns"] = len(ep.conns)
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
                    if nc < M.X.MAXREPLAY and nc < CTL:
                        path = X.designer_path(ep.design_b, c.k, c.a, c.b, None)
                        if path:
                            nc += 1
                            w = max([q[4] for q in path if q[0] == "seg"] or [ep.w])
                            kind = X.replay(ep, c, path, X.make_grids(ep, w))
                            first, det = walk(ep, c, path)
                            res["ctl"].append({"kind": kind, "first": first, "detail": det, "dvias": sum(1 for s in path if s[0] == "via")})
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
                row = {"kind": kind, "dlen": round(M.plen(path), 2), "dvias": sum(1 for s in path if s[0] == "via")}
                if kind in ("pass", "grid snap"):
                    row["first"], row["detail"] = walk(ep, c, path)
                res["rows"].append(row)
    except Exception as e:  # noqa: BLE001
        import traceback
        res["error"] = repr(e)[:300] + traceback.format_exc()[-300:]
    res["seconds"] = round(time.time() - t0, 1)
    (OUT / "walk_boards").mkdir(parents=True, exist_ok=True)
    (OUT / "walk_boards" / (re.sub(r"[^\w.-]", "_", bid) + ".json")).write_text(json.dumps(res, default=str))
    return res


def run():
    sh = (sys.argv[2] if len(sys.argv) > 2 else "0/1").split("/")
    wk = int(sys.argv[3]) if len(sys.argv) > 3 else 24
    cap = float(sys.argv[4]) if len(sys.argv) > 4 else 300.0
    bs = [b for i, b in enumerate(M.boards()) if i % int(sh[1]) == int(sh[0])]
    with Pool(wk) as pool:
        for r in pool.imap_unordered(work, [(b, cap) for b in bs]):
            print(r["board"][:40], len(r["rows"]), len(r["ctl"]), r.get("error", "")[:120], r.get("seconds"), flush=True)


def tally(rows):
    d = {}
    for x in rows:
        d[x["first"]] = d.get(x["first"], 0) + 1
    return {"n": len(rows), **{r: d.get(r, 0) for r in REASONS}}


def agg():
    allr, ctl, nofound = [], [], []
    for p in sorted((OUT / "walk_boards").glob("*.json")):
        w = json.load(open(p))
        ctl += w.get("ctl", [])
        mp = OUT / "boards" / p.name
        mrows = json.load(open(mp)).get("rows", []) if mp.exists() else []
        for i, r in enumerate(w.get("rows", [])):
            if "first" not in r:
                continue
            r["board"] = w["board"]
            allr.append(r)
            if i < len(mrows) and mrows[i].get("kind") == r["kind"] and abs(mrows[i].get("dlen", -1) - r["dlen"]) < 0.01:
                sw = mrows[i].get("sw") or {}
                if not any((sw.get(s) or {}).get("found") for s in M.SWITCHES):
                    nofound.append(r)
    out = {"boards": len(list((OUT / "walk_boards").glob("*.json"))), "errors": [],
           "pass": tally([x for x in allr if x["kind"] == "pass"]),
           "grid_snap": tally([x for x in allr if x["kind"] == "grid snap"]),
           "all_misses": tally(allr), "found_by_no_switch_99": tally(nofound),
           "control_found_by_search": tally(ctl)}
    vs = [x["detail"] for x in allr if x["first"] == "via site not offered"]
    out["via_site_detail"] = {"n": len(vs), "no_free_site_near": sum(1 for d in vs if d.get("why") == "no free site near it"),
                              "thinned_or_limited": sum(1 for d in vs if d.get("why") == "thinned/limited"),
                              "beyond_tries": sum(1 for d in vs if d.get("why") == "beyond tries"),
                              "cell_free_in_F": sum(1 for d in vs if d.get("cell_free")),
                              "two_via": sum(1 for d in vs if d.get("nv") == 2)}
    g = [x["detail"] for x in allr if x["first"] == "grid blocks legal copper"]
    kinds = {}
    for d in g:
        for kk, v in d["kinds"].items():
            kinds[kk] = kinds.get(kk, 0) + v
    out["grid_block_kinds"] = kinds
    out["grid_longest_run_mm_max"] = max([d["longest_run_mm"] for d in g] or [0])
    po = [x["detail"] for x in allr if x["first"] == "plan not offered"]
    out["plan_detail"] = {"n": len(po), "more_than_2_vias": sum(1 for d in po if d.get("nv", 0) > 2)}
    so = [x["detail"] for x in allr if x["first"] == "search order"]
    pops = sorted(d["pops"] for d in so)
    out["search_order"] = {"n": len(so), "median_pops": pops[len(pops) // 2] if pops else None,
                           "found_on_rerun": sum(1 for d in so if d.get("found_on_rerun"))}
    OUT.mkdir(parents=True, exist_ok=True)
    json.dump(out, open(OUT / "walk.json", "w"), indent=1)
    print(json.dumps(out)[:1800])


if __name__ == "__main__":
    (agg if sys.argv[1:2] == ["agg"] else run)()
