"""E219 step 1: write plan variants. usage: e219_plan.py k|p  -> runs/builder/e219/{k,p}_{O,R0,X0,X1}.json
O = designer's via rows + layers on today's path; R0 = today's rows, same bundles, no A*; X = random rows (same count)."""
import importlib.util, json, math, random, sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
A = importlib.util.module_from_spec(spec); sys.modules["autopsy"] = A; spec.loader.exec_module(A)
W = sys.argv[1]
if W == "k":
    PJ = "runs/builder/e209/pcbench__karabas-nano_karabas-nano-revB/plan.json"
    DES = "runs/fixtures/karabas-nano_karabas-nano-revB/raw.kicad_pcb"
else:
    PJ = "runs/builder/e209/pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator/plan.json"
    DES = "runs/fixtures/P8000_WDC_Emulator_P8000_WDC_Emulator/raw.kicad_pcb"
plan = json.load(open(PJ))
g = plan["grid"]
cs = g["cell_mm"]
d = A.parse_board(Path(DES))


def lname(i):
    return d["layers"][i] if 0 <= i < len(d["layers"]) else str(i)


def cell_of(x, y):
    return (int((x - g["x0"]) / cs), int((y - g["y0"]) / cs))


def ctr(c):
    return (g["x0"] + (c[0] + .5) * cs, g["y0"] + (c[1] + .5) * cs)


def path_of(pl):
    cells, lays = [], []
    for s in pl["stretches"]:
        for c in s["cells"]:
            if cells and cells[-1] == tuple(c):
                continue
            cells.append(tuple(c))
            lays.append(s["layer"])
    return cells, lays


other = {"F.Cu": "B.Cu", "B.Cu": "F.Cu"}


def build(pl, n, idxs, lay0):
    cells, _ = path_of(pl)
    rows, cur, st = [], lay0, []
    cut = [0] + list(idxs) + [len(cells) - 1]
    for a, b in zip(cut, cut[1:]):
        st.append({"layer": cur, "cells": [list(c) for c in cells[a:b + 1]]})
        if b < len(cells) - 1:
            nxt = other[cur]
            p, q = cells[max(b - 1, 0)], cells[b]
            x, y = ctr(q)
            rows.append({"cell": list(q), "xy": [round(x, 2), round(y, 2)], "from": cur, "to": nxt, "vias": n,
                         "along": [q[0] - p[0], q[1] - p[1]]})
            cur = nxt
    return {"stretches": st, "via_rows": rows}


byl = {}
for t in d["tracks"]:
    byl.setdefault(d["nets"][t[6]], []).append(t)
stats = {"bundles": len(plan["bundles"]), "with_rows": 0, "rows": 0}
out = {k: json.loads(json.dumps(plan)) for k in ("O", "R0", "X0", "X1")}
for bi, bd in enumerate(plan["bundles"]):
    pl = bd["plan"]
    if pl is None:
        continue
    nets = set(bd["nets"])
    n = bd["wires"]
    cells, lays = path_of(pl)
    if len(cells) < 4:
        continue
    dc = {}
    for net in nets:
        for t in byl.get(net, []):
            L = math.hypot(t[2] - t[0], t[3] - t[1])
            m = max(int(L / (cs / 2)), 1)
            for q in range(m + 1):
                dc.setdefault(cell_of(t[0] + (t[2] - t[0]) * q / m, t[1] + (t[3] - t[1]) * q / m), []).append(lname(t[5]))
    cl = []
    for c in [cell_of(v[0], v[1]) for v in d["vias"] if d["nets"][v[4]] in nets]:
        for e in cl:
            if abs(c[0] - e[0][0]) <= 1 and abs(c[1] - e[0][1]) <= 1:
                e[1] += 1
                break
        else:
            cl.append([c, 1])
    cl = [e for e in cl if e[1] >= max(2, (n + 1) // 2)]
    idxs = []
    for c, _ in cl:
        k = min(range(len(cells)), key=lambda i: abs(cells[i][0] - c[0]) + abs(cells[i][1] - c[1]))
        if abs(cells[k][0] - c[0]) + abs(cells[k][1] - c[1]) <= 4 and 1 <= k <= len(cells) - 2:
            idxs.append(k)
    idxs = sorted(set(idxs))
    if not idxs:
        continue
    stats["with_rows"] += 1
    stats["rows"] += len(idxs)
    cut = [0] + idxs + [len(cells) - 1]
    votes = []
    for a, b in zip(cut, cut[1:]):
        v = {}
        for c in cells[a:b + 1]:
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    for L in dc.get((c[0] + di, c[1] + dj), []):
                        if L in other:
                            v[L] = v.get(L, 0) + 1
        votes.append(v)
    j0 = next((i for i, v in enumerate(votes) if v), None)
    if j0 is None:
        lay0 = lays[0]
    else:
        lay0 = max(votes[j0], key=votes[j0].get)
        if j0 % 2:
            lay0 = other[lay0]
    out["O"]["bundles"][bi]["plan"] = build(pl, n, idxs, lay0)
    out["O"]["bundles"][bi]["noastar"] = 1
    out["R0"]["bundles"][bi]["noastar"] = 1
    for s in (0, 1):
        rnd = random.Random(1000 * s + bi)
        ri = sorted(rnd.sample(range(1, len(cells) - 1), min(len(idxs), len(cells) - 2)))
        out["X%d" % s]["bundles"][bi]["plan"] = build(pl, n, ri, lay0)
        out["X%d" % s]["bundles"][bi]["noastar"] = 1
Path("runs/builder/e219").mkdir(parents=True, exist_ok=True)
for k, v in out.items():
    json.dump(v, open("runs/builder/e219/%s_%s.json" % (W, k), "w"))
print(json.dumps(stats))
