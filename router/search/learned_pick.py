"""E297 learned placement pick (joint-search-v8): make the E292 pool of placements, rank it with the pairwise model
(router/search/e297_weights.json, trained on E292's 8 boards, label = routed open connections), route the top K (3) at
the same time with the e12 inner router, keep the best legal board by (shorts, required joins open, errors).
The model's within-board rank correlation with opens is near 0 (-0.2..0.21), so K=3 routed, not 1, is the point.

usage: python -m router.search.learned_pick <input> <fixed> <output> --budget-s S [--k 3] [--work DIR]
Time plan: placer share = min(PLACER_S, 25% of the budget); routes get the rest minus MARGIN_S and a value estimate.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
WEIGHTS = Path(__file__).with_name("e297_weights.json")
MARGIN_S = 25.0
VALUE_S = 40.0
PLACER_S = 120.0


def _mst(pts):
    n = len(pts)
    P = np.array(pts, float)
    d = np.full(n, 1e18)
    d[0] = 0
    par = [-1] * n
    done = np.zeros(n, bool)
    segs = []
    for _ in range(n):
        j = int(np.argmin(np.where(done, 1e18, d)))
        done[j] = True
        if par[j] >= 0:
            segs.append((P[par[j]], P[j]))
        dd = np.hypot(*(P - P[j]).T)
        m = (~done) & (dd < d)
        d[m] = dd[m]
        for k in np.where(m)[0]:
            par[k] = j
    return segs


def _crossings(segs):
    if len(segs) < 2:
        return 0
    A = np.array([[s[0][0], s[0][1], s[1][0], s[1][1]] for s in segs])
    x1, y1, x2, y2 = [A[:, i][:, None] for i in range(4)]

    def ccw(ax, ay, bx, by, cx, cy):
        return (cy - ay) * (bx - ax) - (by - ay) * (cx - ax)
    d1 = ccw(x1, y1, x2, y2, x1.T, y1.T)
    d2 = ccw(x1, y1, x2, y2, x2.T, y2.T)
    d3 = ccw(x1.T, y1.T, x2.T, y2.T, x1, y1)
    d4 = ccw(x1.T, y1.T, x2.T, y2.T, x2, y2)
    return int(np.triu((d1 * d2 < 0) & (d3 * d4 < 0), 1).sum())


def features(placed: Path) -> list[float]:
    """The 12 placement-only features of scripts/e297_s1.py (same order as WEIGHTS['features'])."""
    import autopsy
    from router.e292_launch import proxies
    row = proxies(Path(placed))
    b = autopsy.parse_board(str(placed))
    names = b["nets"]
    nets = {}
    for p in b["pads"]:
        if p[7] in (0, None, ""):
            continue
        nets.setdefault(p[7], []).append((p[0], p[1]))
    sig, hp, nsig = [], {"pow": 0.0, "sig": 0.0}, 0
    for n, pts in nets.items():
        if len(pts) < 2:
            continue
        nm = str(names[n]).upper()
        pw = any(k in nm for k in ("GND", "VCC", "VDD", "VSS", "+5", "+3", "VBUS", "VIN", "VBAT")) or len(pts) > 25
        xs, ys = [q[0] for q in pts], [q[1] for q in pts]
        hp["pow" if pw else "sig"] += (max(xs) - min(xs)) + (max(ys) - min(ys))
        if pw:
            continue
        nsig += len(pts)
        sig += _mst(pts[:60])
    cr = _crossings(sig)
    x0, y0, x1, y1 = b["bbox"]
    cells, edge = {}, 0
    for p in b["pads"]:
        c = (int((p[0] - x0) // 2), int((p[1] - y0) // 2))
        cells[c] = cells.get(c, 0) + 1
        if min(p[0] - x0, x1 - p[0], p[1] - y0, y1 - p[1]) < 1.0:
            edge += 1
    cnt = sorted(cells.values(), reverse=True) or [0]
    return [row["hpwl_mm"], row["rudy_peak"], row["rudy_over_sum"], cr, cr, cnt[0], sum(cnt[:3]), edge,
            hp["pow"], hp["sig"], nsig, row["rudy_over_sum"] * row["hpwl_mm"]]


def rank(feat_rows, w=None) -> list[int]:
    """Indices of the pool, best predicted first (fewest opens). Features are z-scored within the pool;
    ties go to the lower index (the champion's own settings come first)."""
    if w is None:
        w = json.loads(WEIGHTS.read_text())["w"]
    X = np.array(feat_rows, float)
    s = X.std(0)
    s[s == 0] = 1
    sc = ((X - X.mean(0)) / s) @ np.array(w, float)
    return sorted(range(len(sc)), key=lambda i: (-round(float(sc[i]), 9), i))


def pick_best(values: dict):
    """values: name -> (shorts, open joins, errors) or None. Best by tuple, ties to the first name; None if none."""
    ok = [(tuple(v), n) for n, v in values.items() if v is not None]
    return min(ok, key=lambda t: t[0])[1] if ok else None


def _place_one(inp, fixed, d, name, flags, limit):
    from router.search import place_search as ps
    d.mkdir(parents=True, exist_ok=True)
    req = str(Path(inp).with_suffix(".required.json"))
    cmd = [sys.executable, "-m", "router.place.placer", str(inp), str(fixed), str(d / "placed.kicad_pcb"),
           "--budget-s", "%g" % limit] + [a.replace("{req}", req) for a in flags]
    st, _ = ps._run(cmd, ROOT, limit + 30, d / "placer.log")
    p = d / "placed.kicad_pcb"
    if st != "ok" or not p.is_file():
        return None
    for ext in (".kicad_dru", ".kicad_pro", ".required.json"):
        if Path(inp).with_suffix(ext).exists() and not p.with_suffix(ext).exists():
            shutil.copyfile(Path(inp).with_suffix(ext), p.with_suffix(ext))
    return p


def search(inp, fixed, out, budget_s: float, k: int = 3, work=None, place_fn=None, route_fn=None, value_fn=None,
           p0_fn=None, feat_fn=None) -> dict:
    from router.e292_launch import ROUTER, VARIANTS
    from router.search import place_search as ps
    t0 = time.monotonic()
    inp, fixed, out = Path(inp).resolve(), Path(fixed).resolve(), Path(out).resolve()
    wd = Path(work).resolve() if work else out.parent / (out.stem + ".lp-work")
    if wd.exists():
        shutil.rmtree(wd)
    wd.mkdir(parents=True)
    place = place_fn or _place_one
    p0 = p0_fn or (lambda p: ps.p0_ok(inp, p, fixed))
    featf = feat_fn or features
    plimit = max(10.0, min(PLACER_S, 0.25 * budget_s))
    log = {"router": "learned-pick", "budget_s": budget_s, "k": k, "pool": []}
    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = [ex.submit(place, inp, fixed, wd / str(i), n, f, plimit) for i, (n, f) in enumerate(VARIANTS)]
        placed = [f.result() for f in futs]
    pool, seen = [], {}
    for i, p in enumerate(placed):
        e = {"i": i, "variant": VARIANTS[i][0]}
        log["pool"].append(e)
        if p is None:
            e["status"] = "placer failed"
            continue
        h = ps.sha(p)
        if h in seen:
            e["status"] = "same as %d" % seen[h]
            continue
        if not p0(p):
            e["status"] = "P0 failed"
            continue
        seen[h] = i
        e["status"] = "ok"
        pool.append((i, p))
    if not pool:
        log["error"] = "no legal placement"
        print(json.dumps(log))
        sys.exit(3)
    order = rank([featf(p) for _, p in pool])
    top = [pool[j] for j in order[:k]]
    for i, p in top:
        log["pool"][i]["picked"] = True
    _, p0_path = pool[0]
    ps._copy(p0_path, out)   # a legal answer exists from now on
    left = budget_s - MARGIN_S - VALUE_S - (time.monotonic() - t0)
    rb = max(30.0, left)
    vfn = value_fn or ps.required_value(inp)

    def go(item):
        i, p = item
        r = wd / str(i) / "routed.kicad_pcb"
        if route_fn:
            st = route_fn(p, r, rb)
        else:
            cmd = [a.replace("{i}", str(p)).replace("{o}", str(r)).replace("{b}", "%g" % rb) for a in ROUTER]
            st, _ = ps._run(cmd, ROOT, rb + 20, wd / str(i) / "router.log")
        if st != "ok" or not r.is_file():
            return i, None
        deadline = time.monotonic() + VALUE_S
        try:
            if vfn:
                return i, tuple(vfn(r, p, deadline))
            from router.search import loop
            (wd / str(i) / "val").mkdir(exist_ok=True)
            return i, tuple(loop.value(r, p, wd / str(i) / "val", deadline)["v"])
        except Exception:
            return i, None
    with ThreadPoolExecutor(max_workers=max(1, len(top))) as ex:
        res = dict(ex.map(go, top))
    for i, v in res.items():
        log["pool"][i]["value"] = v
    best = pick_best({"%d" % i: v for i, v in res.items()})
    if best is not None:
        # E300: write the picked PLACEMENT (input copper as given), never the routed trial board
        ps._copy(dict(pool)[int(best)], out)
        log["returned"] = int(best)
    else:   # nothing routed: the first legal placement stays as the answer
        log["returned"] = None
    log["seconds"] = round(time.monotonic() - t0, 1)
    return log


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("fixed")
    ap.add_argument("out")
    ap.add_argument("--budget-s", type=float, default=600.0)
    ap.add_argument("--k", type=int, default=3)
    ap.add_argument("--work", default=None)
    a = ap.parse_args(argv)
    print(json.dumps(search(a.input, a.fixed, a.out, a.budget_s, a.k, a.work)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
