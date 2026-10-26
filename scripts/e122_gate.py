"""E122 step 1 gate: dense-window restore on training-author designer boards.

usage: uv run python scripts/e122_gate.py run [boards=40] [cap_s=240] [workers=24]   (per-board rows in runs/builder/e122/boards/)
       uv run python scripts/e122_gate.py agg                                        (writes runs/builder/e122/gate.json)
(a) pick headroom by the laid-only label; (b) replay of the designer's own path for every connection with no candidate
(window mode and E120's 10% mode); (c) bundles put back one by one against together.
"""
import heapq
import json
import math
import os
import random
import re
import sys
import tempfile
import time
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, "tools")
from router.learn.restore import env as E  # noqa: E402
from router.finish import grouped_vias as G  # noqa: E402
import autopsy as A  # noqa: E402

OUT = Path("runs/builder/e122")
SPL = json.load(open("runs/builder/e076/splits.json"))
MAXROLL = 5       # candidates rolled out per decision
MAXDEC = 4        # decisions per board
MAXREPLAY = 14    # replays per board and mode


def pick_boards():
    seen, out = set(), []
    tr = list(SPL["train"])
    random.Random(11).shuffle(tr)
    for bid in tr:
        au = SPL["author_of"].get(bid)
        if au in seen or au in ("pslab", "p8000", "karabas-nano"):
            continue
        raw, unr = E.paths(bid)
        if not raw.exists() or not unr.exists():
            continue
        if not (60_000 < raw.stat().st_size < 900_000):
            continue
        seen.add(au)
        out.append(bid)
    return out


# ------------------------------------------------------------------ designer path and its legality
def designer_path(b0, k, a, bpt, pads):
    """Shortest copper path of net k between pad centres a and bpt in the designer board: [('seg', L, p, q, w) | ('via', x, y)]."""
    def key(x, y):
        return (round(x, 2), round(y, 2))
    adj, segs, vias = {}, {}, {}
    for t in b0["tracks"]:
        if t[6] != k:
            continue
        u, v = (key(t[0], t[1]), t[5]), (key(t[2], t[3]), t[5])
        ln = math.hypot(t[2] - t[0], t[3] - t[1])
        adj.setdefault(u, []).append((v, ln))
        adj.setdefault(v, []).append((u, ln))
        segs[(u, v)] = segs[(v, u)] = (t[5], (t[0], t[1]), (t[2], t[3]), t[4])
    for v in b0["vias"]:
        if v[4] != k:
            continue
        ls = [L for L in range(len(b0["layers"])) if v[5] & (1 << L)]
        for L1 in ls:
            for L2 in ls:
                if L1 != L2:
                    u, w = (key(v[0], v[1]), L1), (key(v[0], v[1]), L2)
                    adj.setdefault(u, []).append((w, 0.0))
                    vias[(u, w)] = (v[0], v[1])
    nodes = list(adj)
    # pads join the layers of a node at their centre
    ka, kb = key(*a), key(*bpt)
    starts = [n for n in nodes if n[0] == ka]
    goals = {n for n in nodes if n[0] == kb}
    if not starts or not goals:
        return None
    dist, par, heap = {s: 0.0 for s in starts}, {}, [(0.0, i, s) for i, s in enumerate(starts)]
    heapq.heapify(heap)
    seen = set()
    while heap:
        d, _, u = heapq.heappop(heap)
        if u in seen:
            continue
        seen.add(u)
        if u in goals:
            path = []
            while u in par:
                p = par[u]
                if (p, u) in vias:
                    path.append(("via",) + vias[(p, u)])
                elif (p, u) in segs:
                    s = segs[(p, u)]
                    path.append(("seg", s[0], s[1], s[2], s[3]))
                u = p
            return path
        for v, ln in adj.get(u, ()):
            if d + ln < dist.get(v, 1e18):
                dist[v], par[v] = d + ln, u
                heapq.heappush(heap, (d + ln, len(dist) + len(par), v))
    return None


def cells_of(g, p, q):
    n = max(1, int(math.hypot(q[0] - p[0], q[1] - p[1]) / (g.g * 0.5)))
    for i in range(n + 1):
        yield g.cell(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n)


def replay(ep, c, path, grids):
    """Run the designer's path through the legality grids. Returns 'pass' or the rule that refuses it."""
    F = ep.F
    k = c.k
    worst = 0
    names = ["pass", "grid snap", "mask/class clearance", "clearance to our laid copper", "pad or edge", "via spacing/hole", "layer"]
    for step in path:
        if step[0] == "seg":
            _, L, p, q, w = step
            if L >= ep.nl:
                worst = max(worst, 6)
                continue
            for (cy, cx) in cells_of(F.g, p, q):
                v = F.g.full[L][cy, cx]
                if v in (0, k):
                    continue
                # refused by the finisher's grid; which grid still accepts it?
                if grids["eff"].full[L][cy, cx] in (0, k):
                    worst = max(worst, 1)
                elif grids["raw"].full[L][cy, cx] in (0, k):
                    worst = max(worst, 2)
                elif grids["eff"].pads[L][cy, cx] != 0:
                    worst = max(worst, 4)
                else:
                    worst = max(worst, 3)
        else:
            _, x, y = step
            cy, cx = F.g.cell(x, y)
            v = F.g.vfull[cy, cx]
            if v in (0, k):
                continue
            if grids["eff"].vfull[cy, cx] in (0, k):
                worst = max(worst, 1)
            elif grids["raw"].vfull[cy, cx] in (0, k):
                worst = max(worst, 2)
            elif grids["eff"].vpads[cy, cx] != 0:
                worst = max(worst, 4)
            else:
                worst = max(worst, 5)
    return names[worst]


def make_grids(ep, w):
    """Exact-geometry grids at the designer's width (no half-cell inflation): effective clearance and the board's own."""
    r = ep.rules
    raw_c = A.board_rules(ep.input, None, routed=ep.b)["clearance"]
    pitch = ep.F.g.g
    return {"eff": A.Grid(ep.b, r["clearance"], w, r["via"], r["edge_clearance"], pitch=pitch),
            "raw": A.Grid(ep.b, raw_c, w, r["via"], r["edge_clearance"], pitch=pitch)}


def replay_one(ep, c):
    """Right when c found no candidate: the designer's path through the legality grids -> a rule name, or 'no designer path'."""
    path = designer_path(ep.design_b, c.k, c.a, c.b, None)
    if not path:
        return "no designer path"
    w = max([q[4] for q in path if q[0] == "seg"] or [ep.w])
    return replay(ep, c, path, make_grids(ep, w))


def summarize(nocand):
    out = {"n": len(nocand["list"]) + nocand.get("skipped", 0), "tested": 0, "no_designer_path": 0, "counts": {}}
    for res in nocand["list"]:
        if res == "no designer path":
            out["no_designer_path"] += 1
            continue
        out["tested"] += 1
        out["counts"][res] = out["counts"].get(res, 0) + 1
    return out


# ------------------------------------------------------------------ bundles (E120's rule)
def bundles(ep):
    rs = set(ep.removed)
    segs = [t for t in ep.design_b["tracks"] if t[6] in rs]
    pitch = ep.w + 0.2
    adj = {k: set() for k in rs}
    for i, s in enumerate(segs):
        ls = math.hypot(s[2] - s[0], s[3] - s[1])
        if ls < 0.5:
            continue
        ux, uy = (s[2] - s[0]) / ls, (s[3] - s[1]) / ls
        for t in segs[i + 1:]:
            if t[6] == s[6] or t[5] != s[5]:
                continue
            lt = math.hypot(t[2] - t[0], t[3] - t[1])
            if lt < 0.5 or abs(ux * (t[3] - t[1]) / lt - uy * (t[2] - t[0]) / lt) > 0.09:
                continue
            if abs((t[0] - s[0]) * uy - (t[1] - s[1]) * ux) > 1.3 * pitch:
                continue
            a0, a1 = sorted(((t[0] - s[0]) * ux + (t[1] - s[1]) * uy, (t[2] - s[0]) * ux + (t[3] - s[1]) * uy))
            if min(ls, a1) - max(0, a0) >= 2.0:
                adj[s[6]].add(t[6])
                adj[t[6]].add(s[6])
    seen, groups = set(), []
    for k in rs:
        if k in seen or not adj[k]:
            continue
        st, comp = [k], set()
        while st:
            x = st.pop()
            if x in comp:
                continue
            comp.add(x)
            st += list(adj[x])
        seen |= comp
        groups.append(comp)
    return groups


def run_all(ep, order, together_groups=None, deadline=None, nocand_out=None, grids_fn=None):
    """Plain restore in `order`. With together_groups: a connection whose net is in a group and follows a connection of the
    same group takes the attract-weighted path beside the last laid net of the group when one exists. Returns laid set."""
    laid, last, gid = set(), {}, {}
    for i, grp in enumerate(together_groups or []):
        for k in grp:
            gid[k] = i
    for c in order:
        if deadline and time.time() > deadline:
            break
        cs = ep.candidates(c)
        pick = cs[0] if cs else None
        if together_groups and c.k in gid and gid[c.k] in last:
            common = [L for L in c.la if L in c.lb]
            for L in common:
                r = E.route_weighted(ep.F, c.k, L, c.a, c.b, margin=max(9.0, G._band(c)), halo=0.0, attract=last[gid[c.k]])
                if r:
                    ln = sum(math.hypot(r[i + 1][0] - r[i][0], r[i + 1][1] - r[i][1]) for i in range(len(r) - 1))
                    pick = {"pieces": [(L, r)], "vias": [], "how": "bundle", "len": ln, "cost": ln, "layers": [L]}
                    break
        if pick is None:
            if nocand_out is not None and grids_fn is not None and len(nocand_out["list"]) < MAXREPLAY:
                nocand_out["list"].append(grids_fn(c))
            elif nocand_out is not None:
                nocand_out["skipped"] = nocand_out.get("skipped", 0) + 1
            continue
        ep.commit(c, pick)
        laid.add(id(c))
        if c.k in gid:
            last[gid[c.k]] = c.k
    return laid


def work(args):
    bid, cap = args
    t0 = time.time()
    res = {"board": bid, "author": SPL["author_of"].get(bid)}
    try:
        res["window"] = window_mode(bid, t0, cap)
    except Exception as e:  # noqa: BLE001
        res["window_error"] = repr(e)[:300]
    try:
        res["e120"] = e120_mode(bid, t0 + cap * 1.6)
    except Exception as e:  # noqa: BLE001
        res["e120_error"] = repr(e)[:300]
    res["seconds"] = round(time.time() - t0, 1)
    (OUT / "boards").mkdir(parents=True, exist_ok=True)
    (OUT / "boards" / (re.sub(r"[^\w.-]", "_", bid) + ".json")).write_text(json.dumps(res, default=str))
    return res


def e120_mode(bid, deadline):
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as td:
        ep = E.Episode(bid, td, ratio=0.10, seed=1)
        r = {"conns": len(ep.conns)}
        if len(ep.conns) < 3:
            return r
        nocand = {"list": []}
        laid = run_all(ep, ep.conns, deadline=deadline, nocand_out=nocand, grids_fn=lambda c: replay_one(ep, c))
        r["laid"], r["nocand"] = len(laid), len(ep.conns) - len(laid)
        r["replay"] = summarize(nocand)
        return r


def window_mode(bid, t0, cap):
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as td:
        ep = E.Episode(bid, td, window=20.0)
        r = {"nets": len(ep.removed), "conns": len(ep.conns), "box": [round(x, 1) for x in (ep.window or ())]}
        if len(ep.conns) < 4:
            r["skip"] = "few conns"
            return r
        deadline = t0 + cap
        # plain base run, with replay of the no-candidate ones
        snap0 = ep.snapshot()
        nocand = {"list": []}
        laid = run_all(ep, ep.conns, deadline=deadline, nocand_out=nocand, grids_fn=lambda c: replay_one(ep, c))
        r["plain_laid"], r["plain_nocand"] = len(laid), len(ep.conns) - len(laid)
        r["replay"] = summarize(nocand)
        ep.restore(snap0)
        # (a) decisions: label = removed connections laid legally (plain picks for the rest) / removed
        decisions, multi, picks = [], 0, 0
        n = len(ep.conns)
        for i, c in enumerate(ep.conns):
            cs = ep.candidates(c)
            if not cs:
                continue
            picks += 1
            if len(cs) >= 2:
                multi += 1
                if len(decisions) < MAXDEC and time.time() < deadline:
                    snap = ep.snapshot()
                    labs = []
                    for cand in cs[:MAXROLL]:
                        ep.commit(c, cand)
                        m = ep.plain_rest(i + 1, deadline)
                        labs.append({"laid": 1 + m, "cost": round(cand["cost"], 2), "how": cand["how"]})
                        ep.restore(snap)
                    decisions.append({"i": i, "n": len(cs), "cands": labs})
            ep.commit(c, cs[0])
        r.update(removed=n, picks=picks, multi=multi, decisions=decisions)
        r["headroom_n"] = sum(1 for d in decisions if max(x["laid"] for x in d["cands"]) > d["cands"][0]["laid"])
        r["decisions_n"] = len(decisions)
        # (c) bundles: one by one (the plain run above) against together
        ep.restore(snap0)
        groups = [g for g in bundles(ep) if sum(1 for c in ep.conns if c.k in g) >= 2]
        r["bundle_groups"] = [sorted(g) for g in groups]
        if groups:
            in_b = {id(c) for c in ep.conns if any(c.k in g for g in groups)}
            r["bundle_conns"] = len(in_b)
            r["bundle_plain_laid"] = sum(1 for c in ep.conns if id(c) in in_b and id(c) in laid)
            order = sorted(ep.conns, key=lambda c: (next((i for i, g in enumerate(groups) if c.k in g), 99), c.len))
            lt = run_all(ep, order, together_groups=groups, deadline=deadline + cap * 0.3)
            r["bundle_together_laid"] = sum(1 for c in ep.conns if id(c) in in_b and id(c) in lt)
            r["all_together_laid"] = len(lt)
        return r


def run():
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 40
    cap = float(sys.argv[3]) if len(sys.argv) > 3 else 240.0
    wk = int(sys.argv[4]) if len(sys.argv) > 4 else 24
    cand = pick_boards()[: int(n * 1.8)]
    ok = 0
    with Pool(wk) as pool:
        for r in pool.imap_unordered(work, [(b, cap) for b in cand]):
            w = r.get("window", {})
            ok += bool(w.get("decisions_n"))
            print(r["board"][:40], w.get("conns"), w.get("decisions_n"), w.get("headroom_n"),
                  r.get("window_error") or r.get("e120_error") or "", r["seconds"], flush=True)


def agg():
    rows = [json.load(open(p)) for p in sorted((OUT / "boards").glob("*.json"))]
    W = [r["window"] for r in rows if "window" in r and r["window"].get("conns", 0) >= 4]
    dec = sum(w.get("decisions_n", 0) for w in W)
    hr = sum(w.get("headroom_n", 0) for w in W)
    boards_dec = sum(1 for w in W if w.get("decisions_n"))
    multi = sum(w.get("multi", 0) for w in W)
    picks = sum(w.get("picks", 0) for w in W)

    def rules(key):
        tot, c = {"n": 0, "tested": 0, "no_designer_path": 0}, {}
        for r in rows:
            x = (r.get("window") if key == "window" else r.get("e120")) or {}
            rp = x.get("replay")
            if not rp:
                continue
            for q in tot:
                tot[q] += rp[q]
            for kk, v in rp["counts"].items():
                c[kk] = c.get(kk, 0) + v
        tot["by_result"] = c
        return tot
    bc = [w for w in W if w.get("bundle_conns")]
    g = {
        "boards_total": len(rows), "window_boards": len(W), "window_boards_with_decisions": boards_dec,
        "a_decisions": dec, "a_headroom": hr, "a_headroom_share": round(hr / dec, 4) if dec else None,
        "a_picks": picks, "a_picks_with_choice": multi,
        "a_gate": "pass" if dec and hr / dec >= 0.10 else "FAIL (under 10%)",
        "b_window": rules("window"), "b_e120": rules("e120"),
        "window_conns": sum(w.get("conns", 0) for w in W),
        "window_plain_laid": sum(w.get("plain_laid", 0) for w in W),
        "window_nocand": sum(w.get("plain_nocand", 0) for w in W),
        "c_boards_with_bundle": len(bc), "c_bundle_conns": sum(w["bundle_conns"] for w in bc),
        "c_one_by_one_laid": sum(w["bundle_plain_laid"] for w in bc),
        "c_together_laid": sum(w["bundle_together_laid"] for w in bc),
        "c_board_total_plain": sum(w.get("plain_laid", 0) for w in bc),
        "c_board_total_together": sum(w.get("all_together_laid", 0) for w in bc),
        "e120_nocand": sum((r.get("e120") or {}).get("nocand", 0) for r in rows),
        "e120_conns": sum((r.get("e120") or {}).get("conns", 0) for r in rows),
        "errors": [r.get("window_error") or r.get("e120_error") for r in rows if r.get("window_error") or r.get("e120_error")][:5],
    }
    OUT.mkdir(parents=True, exist_ok=True)
    json.dump(g, open(OUT / "gate.json", "w"), indent=1)
    json.dump(rows, open(OUT / "rows.json", "w"), default=str)
    print(json.dumps(g))


if __name__ == "__main__":
    (agg if sys.argv[1:2] == ["agg"] else run)()
