"""E237 (default off): every connection its own one-wire bundle on the designer path; copy of e236_arm_d with the bundle split.
Orig: E236 arm D lay-only from the designer's own paths as the plan.
plan.json bundles' paths = the designer's copper of the bundle's first net (first wire), as 4-connected cells with layer stretches
and via rows; guided.py lays it. usage: e236_arm_d.py [out]"""
import heapq
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "router"))
import e235_job as E  # noqa: E402

RAW = ROOT / "runs/fixtures/P8000_WDC_Emulator_P8000_WDC_Emulator/raw.kicad_pcb"


def designer_plan(inp, out):
    from router.core import plan as P
    A = P._autopsy()
    b = A.parse_board(Path(inp))
    rules = A.board_rules(inp)
    cj = json.load(open(E.H_DIR / "copy.json"))
    keep = set(cj["swap_nets"]) | set(cj["dropped_nets"])
    seg = [x for x in A.ratsnest(b, max_pads=5000) if b["nets"][x[4]] in keep]
    found = A.find_bundles(b, inp, seg)
    d = P.load_designer(A, RAW, ROOT / "runs/builder/e236/tmp")
    g = P.Grid(b, rules, cell=2.5, util=1.0)
    layers = b["layers"]
    inb = set()
    for bd in found:
        for pa, pb in zip(bd["ends_a"], bd["ends_b"]):
            inb.add((tuple(pa), tuple(pb)))
            inb.add((tuple(pb), tuple(pa)))
    singles = []
    for s in seg:
        if A._is_power(b["nets"][s[4]]):
            continue
        pa, pb = (round(s[0], 2), round(s[1], 2)), (round(s[2], 2), round(s[3], 2))
        if (pa, pb) not in inb:
            singles.append({"wires": 1, "ends_a": [list(pa)], "ends_b": [list(pb)], "nets": [b["nets"][s[4]]],
                            "a": None, "b": None, "order": [0]})
    allb = []
    for bd in found:   # E237: each wire of a bundle its own one-wire bundle, in bundle order, tagged with its bundle
        for k, (pa_, pb_) in enumerate(zip(bd["ends_a"], bd["ends_b"])):
            allb.append({"wires": 1, "ends_a": [pa_], "ends_b": [pb_], "nets": [bd["nets"][k]], "a": None, "b": None,
                         "order": [0], "bundle": found.index(bd)})
    allb += singles

    def key(x, y):
        import os
        kp = int(os.environ.get("E238_KEYP", "1"))   # E238: 3 = the designer's exact coordinates (default 1: rounded to 0.1)
        return (round(x, kp), round(y, kp))

    def path_for(net, pa, pb):
        adj = {}
        for t in d["tracks"]:
            if d["nets"][t[6]] != net:
                continue
            u, v = (*key(t[0], t[1]), t[5]), (*key(t[2], t[3]), t[5])
            w = math.hypot(t[0] - t[2], t[1] - t[3])
            adj.setdefault(u, []).append((v, w))
            adj.setdefault(v, []).append((u, w))
        for v in d["vias"]:
            if d["nets"][v[4]] != net:
                continue
            ns = [n for n in adj if n[:2] == key(v[0], v[1])]
            for u in ns:
                for w_ in ns:
                    if u != w_:
                        adj[u].append((w_, 0.0))

        for p_ in d["pads"]:   # E237: a through pad joins the net's two layers (unless it is this connection's own end)
            if d["nets"][p_[7]] != net or p_[5] != 2:
                continue
            if any(math.hypot(p_[0] - e[0], p_[1] - e[1]) < 0.3 for e in (pa, pb)):
                continue
            ns = [n for n in adj if n[:2] == key(p_[0], p_[1])]
            for u in ns:
                for w_ in ns:
                    if u != w_:
                        adj[u].append((w_, 0.0))

        def near(p):
            c = [n for n in adj if math.hypot(n[0] - p[0], n[1] - p[1]) < 0.3]
            return c
        best = None
        for s0 in near(pa):
            dist, prev, pq = {s0: 0.0}, {}, [(0.0, s0)]
            while pq:
                dd, u = heapq.heappop(pq)
                if dd > dist.get(u, 1e18):
                    continue
                for v, w in adj[u]:
                    if dd + w < dist.get(v, 1e18):
                        dist[v], prev[v] = dd + w, u
                        heapq.heappush(pq, (dd + w, v))
            for t0 in near(pb):
                if t0 in dist and (best is None or dist[t0] < best[0]):
                    best = (dist[t0], s0, t0, dict(prev))
        if best is None:
            return None
        _, s0, t0, prev = best
        pts, u = [t0], t0
        while u != s0:
            u = prev[u]
            pts.append(u)
        return pts[::-1]

    def to_plan(pts, n):
        cells = []

        def add(x, y, li):
            c = g.cell_of(x, y)
            if not cells or cells[-1][:2] != c or cells[-1][2] != li:
                cells.append((c[0], c[1], li))
        add(pts[0][0], pts[0][1], pts[0][2])
        for u, v in zip(pts, pts[1:]):
            m = max(int(math.hypot(v[0] - u[0], v[1] - u[1]) / 0.5), 1)
            for q in range(1, m + 1):
                add(u[0] + (v[0] - u[0]) * q / m, u[1] + (v[1] - u[1]) * q / m, v[2] if q == m else u[2])
        full = [cells[0]]
        for c in cells[1:]:
            p = full[-1]
            if c[2] == p[2]:
                while (p[0], p[1]) != (c[0], c[1]):
                    if p[0] != c[0]:
                        p = (p[0] + (1 if c[0] > p[0] else -1), p[1], p[2])
                    else:
                        p = (p[0], p[1] + (1 if c[1] > p[1] else -1), p[2])
                    full.append(p)
            else:
                full.append((p[0], p[1], c[2]))
        stretches, rows, cur = [], [], [full[0]]
        for k, (s, t) in enumerate(zip(full, full[1:])):
            if t[2] != s[2]:
                stretches.append({"layer": layers[cur[0][2]], "cells": [[c[0], c[1]] for c in cur]})
                cx, cy = g.center(s[0], s[1])
                prv = full[max(k - 1, 0)]
                rows.append({"cell": [s[0], s[1]], "xy": [round(cx, 2), round(cy, 2)], "from": layers[s[2]], "to": layers[t[2]],
                             "vias": n, "along": [s[0] - prv[0], s[1] - prv[1]]})
                cur = [t]
            else:
                cur.append(t)
        stretches.append({"layer": layers[cur[0][2]], "cells": [[c[0], c[1]] for c in cur]})
        return {"stretches": stretches, "via_rows": rows}

    plans, miss = [], 0
    for bd in allb:
        bd["wires"] = 1
        pts = path_for(bd["nets"][0], bd["ends_a"][0], bd["ends_b"][0])
        if pts is None:
            miss += 1
            plans.append(None)
        else:
            plans.append(to_plan(pts, bd["wires"]))
            bd["dpts"] = [list(q) for q in pts]
    stats = dict(bundles=len(found), singles=len(singles), unplanned=miss)
    res = {"board": str(inp), "rules": {k: rules[k] for k in ("clearance", "default_width", "via")},
           "grid": {"cell_mm": 2.5, "x0": g.x0, "y0": g.y0, "nx": g.nx, "ny": g.ny, "layers": layers}, "stats": stats,
           "bundles": [dict(nets=bd["nets"], wires=bd["wires"], a=bd.get("a"), b=bd.get("b"), order=bd["order"], bundle=bd.get("bundle"), dpts=bd.get("dpts"),
                            ends_a=bd["ends_a"], ends_b=bd["ends_b"], pitch_a=bd.get("pitch_a"), pitch_b=bd.get("pitch_b"), plan=pl)
                       for bd, pl in zip(allb, plans)]}
    Path(out).mkdir(parents=True, exist_ok=True)
    (Path(out) / "plan.json").write_text(json.dumps(res))
    return res


if __name__ == "__main__":
    import shutil
    out = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / "runs/builder/e237")
    out.mkdir(parents=True, exist_ok=True)
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        shutil.copyfile(E.H_DIR / ("input" + ext), out / ("plain_input" + ext))
    r = designer_plan(out / "plain_input.kicad_pcb", out / "plan")
    print(json.dumps(r["stats"]))
