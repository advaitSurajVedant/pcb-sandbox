"""E267 step 1 (measure only): per 'wires'/'via' open of an own-finisher v1 board, lift the target net and the blocker nets
near the open (E259 lift, 10 mm), then re-route ALL their opens together at half pitch with negotiated congestion
(overlap price x1.5 per round + history), write the window back, KiCad DRC, autopsy.
Run: uv run python scripts/e267_negotiate.py <board-substring> [--cls wires,via] [--only k] [--tmax 200]
Writes runs/builder/e267/<stem>.json (one row per open) and prints one JSON line per open."""
from __future__ import annotations

import heapq
import json
import math
import re
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "scripts"))
from router.learn.viaspot import maze_finisher as M  # noqa: E402

AUT = ROOT / "runs/autopsy/own-finisher@v1-e14-c1/dev-v2-rs2"
WIN = 10.0
BLK = re.compile(r"\t\((segment|via)\n(?:\t\t.*\n)*?\t\)\n")
VIA_COST = 10.0
MAX_EXP = 300000
MAX_ROUNDS = 30
MAX_LIFTED_OPENS = int(sys.argv[sys.argv.index("--cap") + 1]) if "--cap" in sys.argv else 14


def dseg(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = 0 if dx == dy == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def lift(txt, ids, nets, a, b):
    want = {ids[n] for n in nets if n in ids}
    out, n_lift, pos = [], 0, 0
    for m in BLK.finditer(txt):
        blk = m.group(0)
        mn = re.search(r"\(net (\d+)\)", blk)
        if not mn or int(mn.group(1)) not in want:
            continue
        pts = [tuple(map(float, g)) for g in re.findall(r"\((?:start|end|at) ([-\d.]+) ([-\d.]+)\)", blk)]
        if any(dseg(x, y, a[0], a[1], b[0], b[1]) <= WIN for x, y in pts):
            out.append(txt[pos:m.start()])
            pos = m.end()
            n_lift += 1
    out.append(txt[pos:])
    return "".join(out), n_lift


def astar_cost(ok, vok, extra, nl, starts, goals, deadline):
    H, W = len(vok), len(vok[0])
    gl = list(goals)
    gy = sum(g[1] for g in gl) / len(gl)
    gx = sum(g[2] for g in gl) / len(gl)
    gset = set(gl)

    def h(y, x):
        dy, dx = abs(y - gy), abs(x - gx)
        return max(dy, dx) + 0.414 * min(dy, dx)
    dist, par, heap = {}, {}, []
    for s in starts:
        dist[s] = 0.0
        heapq.heappush(heap, (h(s[1], s[2]), 0.0, s))
    nb = ((0, 1, 1.0), (1, 0, 1.0), (0, -1, 1.0), (-1, 0, 1.0), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414))
    n = 0
    while heap:
        f, g, cur = heapq.heappop(heap)
        if g > dist.get(cur, 1e18):
            continue
        if cur in gset:
            path = [cur]
            while cur in par:
                cur = par[cur]
                path.append(cur)
            return path[::-1]
        n += 1
        if n > MAX_EXP or (n & 8191 == 0 and time.time() > deadline):
            return None
        L, y, x = cur
        okL, exL = ok[L], extra[L]
        for dy, dx, c in nb:
            yy, xx = y + dy, x + dx
            if not (0 <= yy < H and 0 <= xx < W) or not okL[yy][xx]:
                continue
            if dy and dx and not (okL[y][xx] and okL[yy][x]):
                continue
            nxt = (L, yy, xx)
            ng = g + c + exL[yy][xx]
            if ng < dist.get(nxt, 1e18):
                dist[nxt] = ng
                par[nxt] = cur
                heapq.heappush(heap, (ng + h(yy, xx), ng, nxt))
        if vok[y][x]:
            for L2 in range(nl):
                if L2 == L or not ok[L2][y][x]:
                    continue
                nxt = (L2, y, x)
                ng = g + VIA_COST + extra[L2][y][x]
                if ng < dist.get(nxt, 1e18):
                    dist[nxt] = ng
                    par[nxt] = cur
                    heapq.heappush(heap, (ng + h(y, x), ng, nxt))
    return None


def half_pitch(F):
    def grid(w, F=F):
        if w not in F.grids:
            g1 = F.A.Grid(F.b, F.rules["clearance"], w, max(F.rules["via"], F.vsize), F.rules["edge_clearance"], pitch=None)
            F.grids[w] = F.A.Grid(F.b, F.rules["clearance"], w, max(F.rules["via"], F.vsize), F.rules["edge_clearance"], pitch=g1.g / 2)
        return F.grids[w]
    F.grid = grid


def negotiate(F, opens, tmax):
    """opens: list of autopsy opens (first = target). Returns dict(rounds, converged, routes or None)."""
    t0 = time.time()
    deadline = t0 + tmax
    A = F.A
    items = []
    for o in opens:
        k = F.idx.get(o["net"])
        pa = A._pad_at(F.pads_of.get(k, ()), *o["a"])
        pb = A._pad_at(F.pads_of.get(k, ()), *o["b"])
        if k is None or pa is None or pb is None:
            return {"rounds": 0, "converged": False, "why": "pad"}
        items.append({"o": o, "k": k, "pa": pa, "pb": pb, "w": round(o["width"], 3)})
    grids = {it["w"]: F.grid(it["w"]) for it in items}
    gr0 = next(iter(grids.values()))
    wmax = max(it["w"] for it in items)
    xs = [p for it in items for p in (it["o"]["a"][0], it["o"]["b"][0])]
    ys = [p for it in items for p in (it["o"]["a"][1], it["o"]["b"][1])]
    m = float(sys.argv[sys.argv.index("--margin") + 1]) if "--margin" in sys.argv else 6.0
    cy0, cx0 = gr0.cell(min(xs) - m, min(ys) - m)
    cy1, cx1 = gr0.cell(max(xs) + m, max(ys) + m)
    cy0, cx0 = max(0, min(cy0, cy1)), max(0, min(cx0, cx1))
    cy1, cx1 = min(gr0.H, max(cy0, cy1) + 1), min(gr0.W, max(cx0, cx1) + 1)
    # re-take bounds properly (cy0/cy1 were reused above)
    ya, xa = gr0.cell(min(xs) - m, min(ys) - m)
    yb, xb = gr0.cell(max(xs) + m, max(ys) + m)
    cy0, cy1 = max(0, min(ya, yb)), min(gr0.H, max(ya, yb) + 1)
    cx0, cx1 = max(0, min(xa, xb)), min(gr0.W, max(xa, xb) + 1)
    shape = (cy1 - cy0, cx1 - cx0)
    if shape[0] * shape[1] > 6.0e6:
        return {"rounds": 0, "converged": False, "why": "region %dx%d" % shape}
    for it in items:
        gr = grids[it["w"]]
        k = it["k"]
        it["ok"] = [((gr.full[L][cy0:cy1, cx0:cx1] == 0) | (gr.full[L][cy0:cy1, cx0:cx1] == k)).tolist() for L in range(F.nl)]
        it["vok"] = ((gr.vfull[cy0:cy1, cx0:cx1] == 0) | (gr.vfull[cy0:cy1, cx0:cx1] == k)).tolist()
        loc = lambda cs: {(L, y - cy0, x - cx0) for L, y, x in cs if cy0 <= y < cy1 and cx0 <= x < cx1}  # noqa: E731
        it["st"], it["gl"] = loc(F._cells(gr, it["pa"], k)), loc(F._cells(gr, it["pb"], k))
        if not it["st"] or not it["gl"]:
            return {"rounds": 0, "converged": False, "why": "ends"}
    scratch = np.zeros((F.nl,) + (gr0.H, gr0.W), np.int8)
    clr = gr0.clr
    hist = np.zeros((F.nl,) + shape, np.float32)
    paint = [None] * len(items)   # per item: (nl, h, w) bool
    routes = [None] * len(items)
    P = 1.0

    def paint_route(res):
        for L, ax, ay, bx, by in res["segs"]:
            gr0._capsule([scratch[L]], 1, ax, ay, bx, by, res["w"] / 2 + clr + wmax / 2)
        for x, y in res["vias"]:
            gr0._disk([scratch[L] for L in range(F.nl)], 1, x, y, F.vsize / 2 + clr + wmax / 2)
        arr = scratch[:, cy0:cy1, cx0:cx1] > 0
        scratch[:] = 0
        return arr
    rounds = 0
    for rounds in range(1, MAX_ROUNDS + 1):
        tot = np.zeros((F.nl,) + shape, np.int16)
        for p in paint:
            if p is not None:
                tot += p
        for i, it in enumerate(items):
            if time.time() > deadline:
                return {"rounds": rounds, "converged": False, "why": "time"}
            other = tot - (paint[i] if paint[i] is not None else 0)
            extra = (P * (other > 0) * 1.0 + hist).astype(np.float32)
            if rounds == 1:
                extra = hist * 0
            path = astar_cost(it["ok"], it["vok"], [extra[L].tolist() for L in range(F.nl)], F.nl, it["st"], it["gl"], deadline)
            if not path:
                return {"rounds": rounds, "converged": False, "why": "no path item %d of %d net %s" % (i, len(items), it["o"]["net"][:20])}
            res = F._convert(grids[it["w"]], path, cy0, cx0, it["pa"], it["pb"], it["w"])
            routes[i] = res
            new = paint_route(res)
            if paint[i] is not None:
                tot -= paint[i]
            tot += new
            paint[i] = new
        shared = tot >= 2
        ns = int(shared.sum())
        if ns == 0:
            return {"rounds": rounds, "converged": True, "routes": routes, "items": items}
        hist += shared * 1.0
        P *= 1.5
    return {"rounds": rounds, "converged": False, "why": "shared %d" % ns}


def main():
    key = sys.argv[1]
    classes = (sys.argv[sys.argv.index("--cls") + 1] if "--cls" in sys.argv else "wires,via").split(",")
    only = int(sys.argv[sys.argv.index("--only") + 1]) if "--only" in sys.argv else None
    tmax = float(sys.argv[sys.argv.index("--tmax") + 1]) if "--tmax" in sys.argv else 200.0
    from router.fr_keepout import last_pass
    f = next(p for p in sorted(AUT.glob("*.json")) if key in p.name and p.name != "summary.json")
    d = json.load(open(f))
    routed, inp = ROOT / d["routed"], ROOT / d["input"]
    outd = ROOT / "runs/builder/e267"
    outd.mkdir(parents=True, exist_ok=True)
    opens = [o for o in d["list"] if o["class"] in classes]
    txt = routed.read_text()
    ids = {nm.replace('\\"', '"'): int(i) for i, nm in re.findall(r'^\s*\(net (\d+) "((?:[^"\\]|\\.)*)"\)', txt, re.M)}
    b0, _, bt0 = last_pass._score(routed, inp)
    rows = []
    for k, o in enumerate(opens):
        if only is not None and k != only:
            continue
        t0 = time.time()
        row = {"board": f.stem[-20:], "k": k, "net": o["net"][:30], "cls": o["class"], "lifted_nets": 0, "rounds": 0,
               "converged": False, "joined": False, "drc_new": None, "types": None, "opens": [b0[1], None], "why": ""}
        lp = outd / ("lift_%s_%d.kicad_pcb" % (f.stem[-12:], k))
        try:
            blockers = o.get("blockers") or []
            ltxt, n = lift(txt, ids, blockers, o["a"], o["b"])
            # also lift the target net's own copper near the gap? the target is open already: keep it.
            lp.write_text(ltxt)
            for ext in (".kicad_pro", ".kicad_dru"):
                if routed.with_suffix(ext).exists():
                    lp.with_suffix(ext).write_bytes(routed.with_suffix(ext).read_bytes())
            F = M.Finisher(lp, inp)
            half_pitch(F)
            nets = set(blockers) | {o["net"]}
            res = F.A.autopsy(str(lp), str(inp), crossings_budget=0)
            todo = [x for x in res["list"] if x["net"] in nets]
            same = lambda x: x["net"] == o["net"] and (abs(x["a"][0] - o["a"][0]) < 0.01 or abs(x["a"][0] - o["b"][0]) < 0.01)  # noqa: E731
            tgt = [x for x in todo if same(x)]
            rest = sorted([x for x in todo if not same(x)], key=lambda x: x["length"])
            row["lifted_nets"], row["lifted_opens"] = len({x["net"] for x in rest}), len(rest)
            if not tgt:
                row["why"] = "target not found"
            elif len(rest) > MAX_LIFTED_OPENS:
                row["why"] = "too many lifted opens %d" % len(rest)
            else:
                r = negotiate(F, tgt[:1] + rest, tmax)
                row["rounds"], row["converged"], row["why"] = r["rounds"], r["converged"], r.get("why", "")
                if r["converged"]:
                    chunks = []
                    for it, rt in zip(r["items"], r["routes"]):
                        chunks.append(M.lines_for(F, ids, it["o"]["net"], rt)[0])
                    cand = outd / ("cand_%s_%d.kicad_pcb" % (f.stem[-12:], k))
                    M.write(lp, cand, chunks)
                    for ext in (".kicad_pro", ".kicad_dru"):
                        if routed.with_suffix(ext).exists():
                            cand.with_suffix(ext).write_bytes(routed.with_suffix(ext).read_bytes())
                    b1, _, bt1 = last_pass._score(cand, inp)
                    new = {t: n_ - bt0.get(t, 0) for t, n_ in bt1.items() if n_ > bt0.get(t, 0)}
                    row["opens"][1] = b1[1]
                    row["drc_new"] = sum(new.values()) + max(0, b1[0] - b0[0])
                    row["types"] = new
                    after = F.A.autopsy(str(cand), str(inp), crossings_budget=0)
                    row["joined"] = not any(x["net"] in nets for x in after["list"])
                    cand.unlink(missing_ok=True)
        except Exception as e:  # noqa: BLE001
            row["why"] = "err %s %s" % (type(e).__name__, str(e)[:80])
        lp.unlink(missing_ok=True)
        row["s"] = round(time.time() - t0)
        rows.append(row)
        print(json.dumps(row), flush=True)
    if only is None:
        (outd / (f.stem.split("__", 1)[-1] + ".json")).write_text(json.dumps(rows, indent=1))


main()
