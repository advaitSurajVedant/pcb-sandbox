"""E544 step 1: per Aleste straggler bundle, is there room for all N wires along its routed sibling's path?
Offline, no copper written. usage: uv run python scripts/e544_corridor.py  -> runs/builder/e544/{table.json,report.md,call.md}
Method: reference = nearest routed sibling's copper path (neighbour_path from e543). Every 0.5 mm along it, cast a
perpendicular ray both ways on the station's layer; free = a track centre of that width keeps clearance from other
nets' copper (the bundle's own nets are movable, so ignored). Room = free centre interval; need = (N-1)*(w+clr).
Via stations (layer change): same on all layers with the via size; need = (N-1)*(via+clr)."""
import importlib.util, json, math, sys
import numpy as np
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
spec = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
A = importlib.util.module_from_spec(spec); sys.modules["autopsy"] = A; spec.loader.exec_module(A)
src = (ROOT / "scripts/e543_stragglers.py").read_text()
ns = {"__file__": str(ROOT / "scripts/e543_stragglers.py")}
exec(compile(src[:src.index("def main():")], "e543", "exec"), ns)
neighbour_path = ns["neighbour_path"]
OUT = ROOT / "runs/builder/e544"
DES = ROOT / "runs/fixtures/Aleste-520EX_aleste/raw.kicad_pcb"
STEP, RMAX = 0.5, 4.0


def build(b, own):
    """arrays of other-net copper: tracks per layer, vias, pads per layer"""
    T = {}
    for t in b["tracks"]:
        if t[6] in own: continue
        T.setdefault(t[5], []).append(t[:5])
    T = {k: np.array(v) for k, v in T.items()}
    V = np.array([[v[0], v[1], v[2], v[5]] for v in b["vias"] if v[4] not in own] or np.zeros((0, 4)))
    P = np.array([[p[0], p[1], p[2], p[3], p[6]] for p in b["pads"] if p[7] not in own] or np.zeros((0, 5)))
    return T, V, P


def blocked(q, layers, h, clr, T, V, P):
    """q: (K,2) points. True where a centre of half-width h on any of `layers` violates clearance"""
    bad = np.zeros(len(q), bool)
    for ly in layers:
        a = T.get(ly)
        if a is None: continue
        x1, y1, x2, y2, w = a.T
        dx, dy = x2 - x1, y2 - y1
        L = dx * dx + dy * dy; L[L == 0] = 1
        for i in range(len(q)):
            if bad[i]: continue
            u = np.clip(((q[i, 0] - x1) * dx + (q[i, 1] - y1) * dy) / L, 0, 1)
            d = np.hypot(q[i, 0] - x1 - u * dx, q[i, 1] - y1 - u * dy) - w / 2 - h
            if (d < clr).any(): bad[i] = True
    if len(V):
        for i in range(len(q)):
            if bad[i]: continue
            d = np.hypot(V[:, 0] - q[i, 0], V[:, 1] - q[i, 1]) - V[:, 2] / 2 - h
            if (d < clr).any(): bad[i] = True
    if len(P):
        for i in range(len(q)):
            if bad[i]: continue
            on = np.array([(int(m) >> ly) & 1 for m in P[:, 4] for ly in [layers[0]]]) if len(layers) == 1 else np.ones(len(P), bool)
            if len(layers) > 1: on = np.ones(len(P), bool)
            else: on = np.array([(int(m) >> layers[0]) & 1 for m in P[:, 4]], bool)
            dx = np.maximum(np.abs(P[:, 0] - q[i, 0]) - P[:, 2] / 2, 0)
            dy = np.maximum(np.abs(P[:, 1] - q[i, 1]) - P[:, 3] / 2, 0)
            d = np.hypot(dx, dy) - h
            if ((d < clr) & on).any(): bad[i] = True
    return bad


def room(p, n, layers, h, clr, T, V, P):
    ds = np.arange(-RMAX, RMAX + 1e-9, 0.1)
    pts = np.array(p) + ds[:, None] * np.array(n)
    near = lambda a, r: a
    bad = blocked(pts, layers, h, clr, T, V, P)
    z = len(ds) // 2
    lo = z
    while lo > 0 and not bad[lo - 1]: lo -= 1
    hi = z
    while hi < len(ds) - 1 and not bad[hi + 1]: hi += 1
    # the reference point itself is the sibling's own copper (movable): free by construction
    return ds[hi] - ds[lo], ds[lo], ds[hi]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for run in (1, 2, 3):
        base = ROOT / f"runs/builder/e538/Aleste-520EX-t{run}"
        final, inp = base / "final.kicad_pcb", base / "input.kicad_pcb"
        res = A.autopsy(final, inp, DES, kicad=True)
        clr = res["rules"]["clearance"]
        b = A.parse_board(final); bi = A.parse_board(inp)
        found = A.find_bundles(bi, str(inp), A.ratsnest(bi, max_pads=5000))
        nid = {n: i for i, n in enumerate(b["nets"])}
        openset = {o["net"] for o in res["list"]}
        bundles_of = {}
        for k, f in enumerate(found):
            for n in f["nets"]: bundles_of.setdefault(n, []).append(k)
        for o in res["list"]:
            ks = bundles_of.get(o["net"])
            if not ks: continue
            k = ks[0]; seq = found[k]["nets"]; N = len(seq); i = seq.index(o["net"])
            row = {"run": run, "net": o["net"], "bundle": k, "N": N, "class": o["class"]}
            own = {nid[n] for n in seq}
            me = nid[o["net"]]
            pad_at = lambda pt: min((p for p in b["pads"] if p[7] == me), key=lambda p: math.hypot(p[0] - pt[0], p[1] - pt[1]))
            sa, sb = pad_at(o["a"]), pad_at(o["b"])
            path = None
            for j in sorted(range(N), key=lambda j: abs(j - i)):
                if j == i or seq[j] in openset: continue
                nn = nid[seq[j]]
                na = [p for p in b["pads"] if p[7] == nn]
                if not na: continue
                pa = min(na, key=lambda p: math.hypot(p[0] - sa[0], p[1] - sa[1]))
                pb = min(na, key=lambda p: math.hypot(p[0] - sb[0], p[1] - sb[1]))
                if pa is pb: continue
                path = neighbour_path(b, nn, pa, pb)
                if path: row["ref"] = seq[j]; ref_w = max(x[4] for x in b["tracks"] if x[6] == nn); break
            if not path:
                row.update(label="NO-ROOM", reason="no routed sibling with a copper path (siblings open too)"); rows.append(row); continue
            vs = [v for v in b["vias"] if v[4] in own]
            vsize = max((v[2] for v in vs), default=0.6)
            T, V, P = build(b, own)
            ownpads = [(p[0], p[1]) for p in b["pads"] if p[7] in own]
            alllayers = list(range(len(b["layers"])))
            worst_span, worst_via = None, None
            nspan = nvia = 0
            for (p, ly, kind), (q, ly2, _k) in zip(path, path[1:]):
                pass
            pts = [(pp, ly, kd) for pp, ly, kd in path]
            for (p, ly, kd), (q, ly2, kd2) in zip(pts, pts[1:]):
                if ly != ly2:  # via station
                    d = (q[0] - p[0], q[1] - p[1])
                    # direction from neighbours in the path
                    idx = pts.index((p, ly, kd))
                    a0 = pts[max(idx - 1, 0)][0]; a1 = pts[min(idx + 2, len(pts) - 1)][0]
                    dv = (a1[0] - a0[0], a1[1] - a0[1]); L = math.hypot(*dv) or 1
                    nrm = (-dv[1] / L, dv[0] / L)
                    # bundle wires change layer along its flow; row is perpendicular
                    r, lo, hi = room(p, nrm, alllayers, vsize / 2, clr, T, V, P)
                    need = (N - 1) * (vsize + clr)
                    nvia += 1
                    if worst_via is None or r - need < worst_via["margin"]:
                        worst_via = {"at": [round(p[0], 2), round(p[1], 2)], "room": round(r, 2), "need": round(need, 2), "margin": round(r - need, 2)}
                    continue
                L = math.hypot(q[0] - p[0], q[1] - p[1])
                if L < 1e-6: continue
                dvx, dvy = (q[0] - p[0]) / L, (q[1] - p[1]) / L
                nrm = (-dvy, dvx)
                m = max(int(L // STEP), 1)
                for s in range(m + 1):
                    f = s / m
                    c = (p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f)
                    dpad = min(math.hypot(c[0] - a, c[1] - bb) for a, bb in ownpads)
                    if dpad < 0.8: continue
                    r, lo, hi = room(c, nrm, [ly], ref_w / 2, clr, T, V, P)
                    need = (N - 1) * (ref_w + clr)
                    nspan += 1
                    if worst_span is None or r - need < worst_span["margin"]:
                        worst_span = {"at": [round(c[0], 2), round(c[1], 2)], "layer": b["layers"][ly], "room": round(r, 2), "need": round(need, 2), "margin": round(r - need, 2), "pad_dist": round(dpad, 2)}
            row.update(span=worst_span, via=worst_via, n_span=nspan, n_via=nvia, w=ref_w, clr=clr, via_size=vsize)
            ds = -min(worst_span["margin"] if worst_span else 0, 0)
            dv_ = -min(worst_via["margin"] if worst_via else 0, 0)
            if ds == 0 and dv_ == 0: row.update(label="FITS", reason="")
            else:
                reason = "span" if ds >= dv_ else "via row"
                if reason == "span" and worst_span["pad_dist"] < 3: reason = "pin fan (span within 3 mm of a pad)"
                row.update(label="NO-ROOM", reason=reason, deficit_mm=round(max(ds, dv_), 2))
            rows.append(row)
            print(run, o["net"], row["label"], row.get("reason"), row.get("deficit_mm"), flush=True)
    json.dump(rows, open(OUT / "table.json", "w"), indent=1)
    per = {r: sum(1 for x in rows if x["run"] == r and x["label"] == "FITS") for r in (1, 2, 3)}
    tot = {r: sum(1 for x in rows if x["run"] == r) for r in (1, 2, 3)}
    L = ["# E544 step 1 report (builder, informational)", "", f"FITS per run: {per} of {tot}", "",
         "| run | net | bundle | N | ref sibling | label | reason | deficit mm | span worst (room/need) | via worst (room/need) |", "|--|--|--|--|--|--|--|--|--|--|"]
    for x in rows:
        s, v = x.get("span"), x.get("via")
        L.append(f"| t{x['run']} | {x['net']} | {x['bundle']} | {x['N']} | {x.get('ref','')} | {x['label']} | {x.get('reason','')} | {x.get('deficit_mm','')} | {s and (s['room'], s['need'], 'pad %s' % s['pad_dist'])} | {v and (v['room'], v['need'])} |")
    (OUT / "report.md").write_text("\n".join(L) + "\n")
    print(json.dumps({"fits": per, "total": tot}))


main()
