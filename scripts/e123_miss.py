"""E123 (diagnose): why the finisher's candidate search misses legal designer paths. Measure only; no router default changes.

For every connection E122's window mode left without a candidate (first 14 per board, as E122) whose designer path replays
as 'pass' or 'grid snap': rebuild the state at the moment of failure and rerun the same candidate search with ONE limit
lifted: node cap x4, x16; the site-try limit (G.TRIES) x4; the designer's layer sequence; unlimited via count (via sites
searched near the designer's vias); half grid pitch (grid snap ones, and also run for 'pass' ones for completeness).
The per-board deadline is not part of candidates() (it only stops the loop in run_all), so it cannot cause a miss: recorded as 0.
D003 part: for those refused by 'clearance to our laid copper', shift the blocking bundle (parallel laid wires on the
layer, transitive) one track pitch vs only the blocking wires, and replay the designer path.

usage: uv run python scripts/e123_miss.py run [shard=0/1] [workers=24] [cap_s=300]
       uv run python scripts/e123_miss.py agg      (writes runs/builder/e123/miss.json)
"""
import copy
import heapq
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
import e122_gate as X  # noqa: E402
from router.learn.restore import env as E  # noqa: E402
from router.finish import grouped_vias as G  # noqa: E402
import autopsy as A  # noqa: E402

OUT = Path("runs/builder/e123")
SWITCHES = ["cap4", "cap16", "tries4", "layers", "vias", "halfgrid"]


class _HQ:
    n = 0

    def __getattr__(self, k):
        return getattr(heapq, k)

    def heappop(self, h):
        _HQ.n += 1
        return heapq.heappop(h)


G.heapq = _HQ()
_orig_route = G.Field.route
_orig_rw = E.route_weighted


def set_cap(mult):
    def r(self, k, L, p, q, margin=5.0, max_exp=250000):
        return _orig_route(self, k, L, p, q, margin, int(max_exp * mult))

    def rw(F, k, L, p, q, margin=9.0, halo=3.0, max_exp=250000, attract=None):
        return _orig_rw(F, k, L, p, q, margin, halo, int(max_exp * mult), attract)
    G.Field.route, E.route_weighted = r, rw


def reset():
    G.Field.route, E.route_weighted = _orig_route, _orig_rw


def layer_seq(path):
    """Designer path (goal to start) -> (layers of pieces in order start to goal, via points)."""
    seq, vias = [], []
    for st in reversed(path):
        if st[0] == "seg":
            if not seq or seq[-1] != st[1]:
                seq.append(st[1])
        else:
            vias.append((st[1], st[2]))
    return seq, vias


def plen(path):
    return sum(math.hypot(s[3][0] - s[2][0], s[3][1] - s[2][1]) for s in path if s[0] == "seg")


def best_len(cs):
    return round(min(c["len"] for c in cs), 2) if cs else None


def try_vias_unlimited(ep, c, seq, vias):
    """Layer plan = designer's, via sites searched near each designer via (best 3 each, up to 60 combos)."""
    F = ep.F
    if not seq or len(seq) != len(vias) + 1 or not vias:
        return []
    band = G._band(c)
    opts = []
    for (vx, vy) in vias:
        o = G.candidates(F, c.k, c.a, c.b, band, 3, near=((vx, vy), 2.0))
        if not o:
            return []
        opts.append(o)
    combos = [[]]
    for o in opts:
        combos = [cb + [s] for cb in combos for s in o]
    combos.sort(key=lambda cb: sum(s[0] for s in cb))
    out = []
    for cb in combos[:60]:
        pts = [(s[1], s[2]) for s in cb]
        if any(math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1]) < ep.sp
               for i in range(len(pts)) for j in range(i + 1, len(pts))):
            continue
        pcs = G._try_plan(F, c, tuple(seq), pts)
        if pcs:
            ln = sum(math.hypot(p[i + 1][0] - p[i][0], p[i + 1][1] - p[i][1]) for _, p in pcs for i in range(len(p) - 1))
            out.append({"len": ln})
            break
    return out


def half_field(ep):
    F0 = ep.F
    F = object.__new__(G.Field)
    g0 = F0.g.g
    F.g = A.Grid(ep.b, ep.rules["clearance"], ep.w + g0, ep.rules["via"], ep.rules["edge_clearance"], pitch=g0 / 2)
    F.b, F.w, F.rules, F.nl = ep.b, ep.w, ep.rules, F0.nl
    F.rt, F.rv, F.vsp = F0.rt, F0.rv, F0.vsp
    return F


def switch_runs(ep, c, kind, path):
    """One switch at a time on the failing connection; returns {switch: {found, best_len, pops, s}}."""
    seq, vias = layer_seq(path)
    res = {}
    for sw in SWITCHES:
        if sw == "halfgrid" and kind != "grid snap":
            res[sw] = None
            continue
        _HQ.n = 0
        t = time.time()
        cs = []
        try:
            if sw in ("cap4", "cap16"):
                set_cap(4 if sw == "cap4" else 16)
                cs = ep.candidates(c)
            elif sw == "tries4":
                G.TRIES, old = G.TRIES * 4, G.TRIES
                try:
                    cs = ep.candidates(c)
                finally:
                    G.TRIES = old
            elif sw == "layers":
                if len(seq) >= 2 and len(vias) <= 2 and len(seq) == len(vias) + 1:
                    old = G.plan_options
                    G.plan_options = lambda cc, nl: [tuple(seq)]
                    try:
                        cs = ep.candidates(c)
                    finally:
                        G.plan_options = old
            elif sw == "vias":
                if len(vias) >= 1 and len(seq) == len(vias) + 1:
                    cs = try_vias_unlimited(ep, c, seq, vias)
            elif sw == "halfgrid":
                set_cap(4)
                F0 = ep.F
                ep.F = half_field(ep)
                try:
                    cs = ep.candidates(c)
                finally:
                    ep.F = F0
        finally:
            reset()
        res[sw] = {"found": bool(cs), "best_len": best_len(cs), "pops": _HQ.n, "s": round(time.time() - t, 2)}
    return res


# ------------------------------------------------------------------ D003: bundle shift vs one-wire shift
def seg_dist(px, py, t):
    x1, y1, x2, y2 = t[0], t[1], t[2], t[3]
    dx, dy = x2 - x1, y2 - y1
    l2 = dx * dx + dy * dy
    u = 0.0 if l2 == 0 else max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / l2))
    return math.hypot(px - (x1 + u * dx), py - (y1 + u * dy))


def blockers(ep, c, path):
    """Indices (into ep.b['tracks']) of our laid wires that block the designer path, and a flag if a fixed object does."""
    g, k = ep.F.g, c.k
    laid = range(ep.nt0, len(ep.b["tracks"]))
    hit, fixed = set(), False
    for st in path:
        if st[0] != "seg":
            continue
        _, L, p, q, w = st
        for (cy, cx) in X.cells_of(g, p, q):
            v = g.full[L][cy, cx]
            if v in (0, k):
                continue
            x, y = g.x0 + cx * g.g, g.y0 + cy * g.g
            found = False
            for i in laid:
                t = ep.b["tracks"][i]
                if t[5] == L and (v == -1 or t[6] == v) and seg_dist(x, y, t) < ep.F.rt + t[4] / 2 + 0.02:
                    hit.add(i)
                    found = True
            if not found:
                fixed = True
    return hit, fixed


def bundle_of(ep, i0):
    T, laid = ep.b["tracks"], list(range(ep.nt0, len(ep.b["tracks"])))
    pitch = ep.w + 0.2
    comp, st = set(), [i0]
    while st:
        i = st.pop()
        if i in comp:
            continue
        comp.add(i)
        s = T[i]
        ls = math.hypot(s[2] - s[0], s[3] - s[1])
        if ls < 0.5:
            continue
        ux, uy = (s[2] - s[0]) / ls, (s[3] - s[1]) / ls
        for j in laid:
            t = T[j]
            if j in comp or t[5] != s[5]:
                continue
            lt = math.hypot(t[2] - t[0], t[3] - t[1])
            if lt < 0.5 or abs(ux * (t[3] - t[1]) / lt - uy * (t[2] - t[0]) / lt) > 0.09:
                continue
            if abs((t[0] - s[0]) * uy - (t[1] - s[1]) * ux) > 1.3 * pitch:
                continue
            a0, a1 = sorted(((t[0] - s[0]) * ux + (t[1] - s[1]) * uy, (t[2] - s[0]) * ux + (t[3] - s[1]) * uy))
            if min(ls, a1) - max(0, a0) >= 2.0:
                st.append(j)
    return comp


def shifted_pass(ep, c, path, move):
    """Shift the wires `move` sideways by one track pitch (either side); True if legal and the designer path then passes."""
    T = ep.b["tracks"]
    d = ep.w + ep.rules["clearance"]
    r, g0 = ep.rules, ep.F.g.g
    for sign in (1, -1):
        new = []
        for i in move:
            t = list(T[i])
            ls = math.hypot(t[2] - t[0], t[3] - t[1]) or 1.0
            nx, ny = -(t[3] - t[1]) / ls * sign * d, (t[2] - t[0]) / ls * sign * d
            t[0] += nx; t[2] += nx; t[1] += ny; t[3] += ny
            new.append(t)
        b2 = dict(ep.b)
        b2["tracks"] = [t for i, t in enumerate(T) if i not in move]
        G2 = A.Grid(b2, r["clearance"], ep.w, r["via"], r["edge_clearance"], pitch=g0)
        ok = True
        for t in new:
            for (cy, cx) in X.cells_of(G2, (t[0], t[1]), (t[2], t[3])):
                if G2.full[t[5]][cy, cx] not in (0, t[6]):
                    ok = False
                    break
            if not ok:
                break
        if not ok:
            continue
        b3 = dict(ep.b)
        b3["tracks"] = b2["tracks"] + new
        G3 = A.Grid(b3, r["clearance"], ep.w + g0, r["via"], r["edge_clearance"], pitch=g0)
        good = True
        for st in path:
            if st[0] == "seg":
                for (cy, cx) in X.cells_of(G3, st[2], st[3]):
                    if G3.full[st[1]][cy, cx] not in (0, c.k):
                        good = False
                        break
            else:
                cy, cx = G3.cell(st[1], st[2])
                if G3.vfull[cy, cx] not in (0, c.k):
                    good = False
            if not good:
                break
        if good:
            return True
    return False


def d003(ep, c, path):
    hit, fixed = blockers(ep, c, path)
    if fixed or not hit:
        return {"movable": False, "blockers": len(hit), "fixed": fixed}
    bund = set()
    sizes = []
    for i in hit:
        b = bundle_of(ep, i)
        sizes.append(len(b))
        bund |= b
    one = shifted_pass(ep, c, path, hit)
    bun = shifted_pass(ep, c, path, bund)
    return {"movable": True, "blockers": len(hit), "bundle_wires": len(bund), "max_bundle": max(sizes),
            "one_wire_pass": one, "bundle_pass": bun}


# ------------------------------------------------------------------ driver
def work(args):
    bid, cap = args
    t0 = time.time()
    res = {"board": bid, "rows": []}
    try:
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as td:
            ep = E.Episode(bid, td, window=20.0)
            res["conns"] = len(ep.conns)
            if len(ep.conns) < 4:
                res["skip"] = "few conns"
                return res
            n = 0
            for c in ep.conns:
                if time.time() - t0 > cap:
                    res["cut"] = True
                    break
                cs = ep.candidates(c)
                if cs:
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
                row = {"kind": kind, "dlen": round(plen(path), 2), "dvias": sum(1 for s in path if s[0] == "via"),
                       "dlayers": len({s[1] for s in path if s[0] == "seg"})}
                if kind in ("pass", "grid snap"):
                    row["sw"] = switch_runs(ep, c, kind, path)
                elif kind == "clearance to our laid copper":
                    row["d003"] = d003(ep, c, path)
                res["rows"].append(row)
    except Exception as e:  # noqa: BLE001
        res["error"] = repr(e)[:300]
    res["seconds"] = round(time.time() - t0, 1)
    (OUT / "boards").mkdir(parents=True, exist_ok=True)
    (OUT / "boards" / (re.sub(r"[^\w.-]", "_", bid) + ".json")).write_text(json.dumps(res, default=str))
    return res


def boards():
    out = []
    for p in sorted((Path("runs/builder/e122/boards")).glob("*.json")):
        r = json.load(open(p))
        if (r.get("window") or {}).get("replay"):
            out.append(r["board"])
    return out


def run():
    sh = (sys.argv[2] if len(sys.argv) > 2 else "0/1").split("/")
    wk = int(sys.argv[3]) if len(sys.argv) > 3 else 24
    cap = float(sys.argv[4]) if len(sys.argv) > 4 else 300.0
    bs = [b for i, b in enumerate(boards()) if i % int(sh[1]) == int(sh[0])]
    with Pool(wk) as pool:
        for r in pool.imap_unordered(work, [(b, cap) for b in bs]):
            print(r["board"][:40], len(r["rows"]), r.get("error", ""), r.get("seconds"), flush=True)


def agg():
    rows = [json.load(open(p)) for p in sorted((OUT / "boards").glob("*.json"))]
    allr = [x for r in rows for x in r.get("rows", [])]
    out = {"boards": len(rows), "errors": [r["error"] for r in rows if r.get("error")][:5],
           "replayed": len(allr), "by_kind": {}}
    for x in allr:
        out["by_kind"][x["kind"]] = out["by_kind"].get(x["kind"], 0) + 1
    sw = {}
    for kind in ("pass", "grid snap"):
        grp = [x for x in allr if x["kind"] == kind]
        d = {"n": len(grp), "deadline": 0, "none_found": 0}
        for s in SWITCHES:
            d[s] = sum(1 for x in grp if (x["sw"].get(s) or {}).get("found"))
        d["any"] = sum(1 for x in grp if any((x["sw"].get(s) or {}).get("found") for s in SWITCHES))
        d["none_found"] = d["n"] - d["any"]
        first = {}
        for x in grp:
            f = next((s for s in SWITCHES if (x["sw"].get(s) or {}).get("found")), None)
            first[f or "none"] = first.get(f or "none", 0) + 1
        d["first"] = first
        pops = [x["sw"][s]["pops"] for x in grp for s in SWITCHES if (x["sw"].get(s) or {}).get("found")]
        d["median_pops_when_found"] = sorted(pops)[len(pops) // 2] if pops else None
        ratios = []
        for x in grp:
            for s in SWITCHES:
                v = x["sw"].get(s)
                if v and v["found"] and x["dlen"] > 0 and v["best_len"]:
                    ratios.append(v["best_len"] / x["dlen"])
                    break
        d["median_len_vs_designer"] = round(sorted(ratios)[len(ratios) // 2], 2) if ratios else None
        d["designer_vias_ge3"] = sum(1 for x in grp if x["dvias"] >= 3)
        sw[kind] = d
    out["switch"] = sw
    dd = [x["d003"] for x in allr if x["kind"] == "clearance to our laid copper"]
    out["d003"] = {"n": len(dd), "not_movable": sum(1 for d in dd if not d["movable"]),
                   "movable": sum(1 for d in dd if d["movable"]),
                   "one_wire_pass": sum(1 for d in dd if d.get("one_wire_pass")),
                   "bundle_pass": sum(1 for d in dd if d.get("bundle_pass")),
                   "bundle_larger_than_one": sum(1 for d in dd if d["movable"] and d["bundle_wires"] > d["blockers"])}
    OUT.mkdir(parents=True, exist_ok=True)
    json.dump(out, open(OUT / "miss.json", "w"), indent=1)
    print(json.dumps(out))


if __name__ == "__main__":
    (agg if sys.argv[1:2] == ["agg"] else run)()
