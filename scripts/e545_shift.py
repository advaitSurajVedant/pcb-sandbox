"""E545: for each E544 NO-ROOM Aleste straggler row, can the other-net wires that fill the missing room shift aside as a group?
Offline, no copper written. usage: uv run python scripts/e545_shift.py -> runs/builder/e545/{table.json,report.md,call.md}
Reuses E544's station walk (sibling path, perpendicular ray, free centre interval). At every deficient station the ray's
obstacles are listed per item (track/via/pad) with the centre interval each blocks. A side's STACK = items whose blocked
intervals chain (overlap/abut) outward from the free interval. SHIFTABLE side: stack has no pad, <=8 distinct nets, and the
free space behind it (to the next obstacle, or the 4 mm window end) >= deficit. CASCADE: not enough behind, but the next
obstacle is again a track-only stack with enough slack. Else STUCK. Row label = worst over its deficient stations
(each station may use its own side). Caveats: board edge ignored, longitudinal extent of the shifted wires not re-checked
(wires are assumed to shift along the whole run), vias in a stack counted as movable with their wire."""
import importlib.util, json, math, sys
import numpy as np
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
src = (ROOT / "scripts/e544_corridor.py").read_text()
ns = {"__file__": str(ROOT / "scripts/e544_corridor.py")}
exec(compile(src[:src.index("\ndef main():")], "e544", "exec"), ns)
A, neighbour_path = ns["A"], ns["neighbour_path"]
OUT = ROOT / "runs/builder/e545"
DES = ns["DES"]
STEP, RMAX = 0.5, 4.0
DS = np.arange(-RMAX, RMAX + 1e-9, 0.1)
Z = len(DS) // 2
MARGIN = 0.05
MAXG = 8


def items_along(p, n, layers, h, clr, b, own):
    """list of (kind, net, mask over DS) for other-net copper blocking a centre of half-width h"""
    pts = np.array(p) + DS[:, None] * np.array(n)
    out = []
    for ti, t in enumerate(b["tracks"]):
        if t[6] in own or t[5] not in layers: continue
        x1, y1, x2, y2, w = t[:5]
        if min(x1, x2) - 6 > p[0] or max(x1, x2) + 6 < p[0] or min(y1, y2) - 6 > p[1] or max(y1, y2) + 6 < p[1]: continue
        dx, dy = x2 - x1, y2 - y1
        L = dx * dx + dy * dy or 1
        u = np.clip(((pts[:, 0] - x1) * dx + (pts[:, 1] - y1) * dy) / L, 0, 1)
        d = np.hypot(pts[:, 0] - x1 - u * dx, pts[:, 1] - y1 - u * dy) - w / 2 - h
        m = d < clr
        if m.any(): out.append(("t", t[6], m, ti))
    for vi, v in enumerate(b["vias"]):
        if v[4] in own: continue
        d = np.hypot(pts[:, 0] - v[0], pts[:, 1] - v[1]) - v[2] / 2 - h
        m = d < clr
        if m.any(): out.append(("v", v[4], m, vi))
    for pi, pd in enumerate(b["pads"]):
        if pd[7] in own: continue
        if not any((int(pd[6]) >> ly) & 1 for ly in layers): continue
        dx = np.maximum(np.abs(pd[0] - pts[:, 0]) - pd[2] / 2, 0)
        dy = np.maximum(np.abs(pd[1] - pts[:, 1]) - pd[3] / 2, 0)
        m = np.hypot(dx, dy) - h < clr
        if m.any(): out.append(("p", pd[7], m, pi))
    return out


def stack(items, start, step):
    """chain outward from index start (first blocked idx) in direction step; returns (members, end_idx, next_free_len, next_idx)"""
    union = np.zeros(len(DS), bool)
    mem = []
    i = start
    # members: items blocking index i, then extend while union continues
    frontier = i
    changed = True
    while changed:
        changed = False
        for it in items:
            if any(x is it for x in mem): continue
            idx = np.nonzero(it[2])[0]
            if len(idx) == 0: continue
            lo, hi = idx.min(), idx.max()
            # item overlaps/abuts the current chain interval
            if step > 0:
                if lo <= frontier + 1 and hi > frontier - 0:
                    mem.append(it); frontier = max(frontier, hi); changed = True
                elif lo <= frontier + 1 and hi <= frontier and it[2][start]: mem.append(it); changed = True
            else:
                if hi >= frontier - 1 and lo < frontier + 0:
                    mem.append(it); frontier = min(frontier, lo); changed = True
                elif hi >= frontier - 1 and lo >= frontier and it[2][start]: mem.append(it); changed = True
    return mem, frontier


def side_eval(items, lo, hi, deficit, side, depth=0):
    """side=+1 hi side, -1 lo side. returns (label, group_nets, slack)"""
    start = hi + 1 if side > 0 else lo - 1
    if start < 0 or start >= len(DS): return "STUCK", set(), 0.0, "window"
    cand = [it for it in items if it[2][start]]
    if not cand: return "STUCK", set(), 0.0, "none"
    mem, fr = stack(items, start, side)
    kinds = {m[0] for m in mem}
    nets = {m[1] for m in mem}
    if "p" in kinds: return "STUCK", nets, 0.0, "pad"
    if len(nets) > MAXG: return "STUCK", nets, 0.0, "group>8"
    # free interval behind the stack in centre space; the stack's far edge moves, next obstacle starts at the first blocked idx > fr
    j = fr + side
    free = 0
    while 0 <= j < len(DS) and not any(it[2][j] for it in items if not any(x is it for x in mem)):
        free += 1; j += side
    # the mask of the stack already includes 2h+clr; behind slack = free centre length + straggler width (h cancels) ~ free*0.1 + ~0.4
    open_end = not (0 <= j < len(DS))
    slack = free * 0.1 + 0.4
    if open_end: slack += 10
    if slack >= deficit + MARGIN: return "SHIFTABLE", nets, slack, "open" if open_end else "gap"
    if depth == 0 and not open_end:
        # cascade: next obstacle stack behind
        rest = [it for it in items if not any(x is it for x in mem)]
        lab2, n2, s2, w2 = side_eval(rest, (fr if side < 0 else fr), fr, deficit - slack + 0.0, side, 1) if False else (None, None, None, None)
        nxt = [it for it in rest if it[2][j]]
        if nxt:
            m2, fr2 = stack(rest, j, side)
            k2 = {m[0] for m in m2}
            if "p" not in k2:
                n2 = {m[1] for m in m2}
                j2 = fr2 + side; f2 = 0
                r2 = [it for it in rest if not any(x is it for x in m2)]
                while 0 <= j2 < len(DS) and not any(it[2][j2] for it in r2):
                    f2 += 1; j2 += side
                s2 = f2 * 0.1 + 0.4 + (10 if not (0 <= j2 < len(DS)) else 0)
                if slack + s2 >= deficit + MARGIN and len(nets | n2) <= MAXG * 2:
                    return "CASCADE", nets | n2, slack + s2, "2 groups"
    return "STUCK", nets, slack, "no slack"


def station_eval(p, n, layers, h, clr, b, own, need):
    items = items_along(p, n, layers, h, clr, b, own)
    bad = np.zeros(len(DS), bool)
    for it in items: bad |= it[2]
    lo = Z
    while lo > 0 and not bad[lo - 1]: lo -= 1
    hi = Z
    while hi < len(DS) - 1 and not bad[hi + 1]: hi += 1
    room = DS[hi] - DS[lo]
    deficit = need - room
    if deficit <= 1e-9: return None
    res = [side_eval(items, lo, hi, deficit, s) for s in (+1, -1)]
    rank = {"SHIFTABLE": 0, "CASCADE": 1, "STUCK": 2}
    best = min(res, key=lambda r: (rank[r[0]], -r[2]))
    return {"deficit": round(deficit, 2), "label": best[0], "nets": sorted(map(int, best[1])), "slack": round(best[2], 2), "why": best[3],
            "sides": [r[0] + ":" + r[3] for r in res]}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    prev = [r for r in json.load(open(ROOT / "runs/builder/e544/table.json")) if r["label"] == "NO-ROOM"]
    rows = []
    for run in (1, 2, 3):
        base = ROOT / f"runs/builder/e538/Aleste-520EX-t{run}"
        final, inp = base / "final.kicad_pcb", base / "input.kicad_pcb"
        res = A.autopsy(final, inp, DES, kicad=True)
        clr = res["rules"]["clearance"]
        b = A.parse_board(final); bi = A.parse_board(inp)
        found = A.find_bundles(bi, str(inp), A.ratsnest(bi, max_pads=5000))
        nid = {n: i for i, n in enumerate(b["nets"])}
        inv = {i: n for n, i in nid.items()}
        openset = {o["net"] for o in res["list"]}
        bundles_of = {}
        for k, f in enumerate(found):
            for n in f["nets"]: bundles_of.setdefault(n, []).append(k)
        for o in res["list"]:
            ks = bundles_of.get(o["net"])
            if not ks: continue
            k = ks[0]; seq = found[k]["nets"]; N = len(seq); i = seq.index(o["net"])
            if not any(r["run"] == run and r["net"] == o["net"] and r["bundle"] == k for r in prev): continue
            own = {nid[n] for n in seq}
            me = nid[o["net"]]
            pad_at = lambda pt: min((p for p in b["pads"] if p[7] == me), key=lambda p: math.hypot(p[0] - pt[0], p[1] - pt[1]))
            sa, sb = pad_at(o["a"]), pad_at(o["b"])
            path, ref_w = None, 0.2
            for j in sorted(range(N), key=lambda j: abs(j - i)):
                if j == i or seq[j] in openset: continue
                nn = nid[seq[j]]
                na = [p for p in b["pads"] if p[7] == nn]
                if not na: continue
                pa = min(na, key=lambda p: math.hypot(p[0] - sa[0], p[1] - sa[1]))
                pb = min(na, key=lambda p: math.hypot(p[0] - sb[0], p[1] - sb[1]))
                if pa is pb: continue
                path = neighbour_path(b, nn, pa, pb)
                if path: ref_w = max(x[4] for x in b["tracks"] if x[6] == nn); break
            row = {"run": run, "net": o["net"], "bundle": k, "N": N}
            if not path:
                row.update(label="STUCK", why="no sibling path"); rows.append(row); continue
            vsize = max((v[2] for v in b["vias"] if v[4] in own), default=0.6)
            alllayers = list(range(len(b["layers"])))
            ownpads = [(p[0], p[1]) for p in b["pads"] if p[7] in own]
            sts = []
            pts = list(path)
            for idx, ((p, ly, kd), (q, ly2, kd2)) in enumerate(zip(pts, pts[1:])):
                if ly != ly2:
                    a0 = pts[max(idx - 1, 0)][0]; a1 = pts[min(idx + 2, len(pts) - 1)][0]
                    dv = (a1[0] - a0[0], a1[1] - a0[1]); L = math.hypot(*dv) or 1
                    e = station_eval(p, (-dv[1] / L, dv[0] / L), alllayers, vsize / 2, clr, b, own, (N - 1) * (vsize + clr))
                    if e: e.update(kind="via", at=[round(p[0], 2), round(p[1], 2)]); sts.append(e)
                    continue
                L = math.hypot(q[0] - p[0], q[1] - p[1])
                if L < 1e-6: continue
                nrm = (-(q[1] - p[1]) / L, (q[0] - p[0]) / L)
                m = max(int(L // STEP), 1)
                for s in range(m + 1):
                    f = s / m
                    c = (p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f)
                    if min(math.hypot(c[0] - a, c[1] - bb) for a, bb in ownpads) < 0.8: continue
                    e = station_eval(c, nrm, [ly], ref_w / 2, clr, b, own, (N - 1) * (ref_w + clr))
                    if e: e.update(kind="span", at=[round(c[0], 2), round(c[1], 2)]); sts.append(e)
            rank = {"SHIFTABLE": 0, "CASCADE": 1, "STUCK": 2}
            if not sts:
                row.update(label="NO-DEFICIT", n_st=0)
            else:
                worst = max(sts, key=lambda e: (rank[e["label"]], e["deficit"]))
                allnets = {x for e in sts for x in e["nets"]}
                lab = worst["label"]
                if lab == "SHIFTABLE" and len(allnets) > MAXG: lab = "CASCADE"
                row.update(label=lab, n_st=len(sts), worst=worst, max_deficit=max(e["deficit"] for e in sts),
                           group_nets=[inv[x] for x in sorted(allnets)][:12], group_size=len(allnets),
                           counts={l: sum(1 for e in sts if e["label"] == l) for l in rank})
            rows.append(row)
            print(run, o["net"], row["label"], row.get("max_deficit"), row.get("group_size"), row.get("worst", {}).get("why"), flush=True)
    json.dump(rows, open(OUT / "table.json", "w"), indent=1)
    per = {r: {l: sum(1 for x in rows if x["run"] == r and x["label"] == l) for l in ("SHIFTABLE", "CASCADE", "STUCK", "NO-DEFICIT")} for r in (1, 2, 3)}
    L = ["# E545 report (builder, informational)", "", f"per run: {per}", "",
         "| run | net | N | label | stations | max deficit | group nets | worst station (kind, at, why, sides) |", "|--|--|--|--|--|--|--|--|"]
    for x in rows:
        w = x.get("worst") or {}
        L.append(f"| t{x['run']} | {x['net']} | {x['N']} | {x['label']} | {x.get('n_st','')} | {x.get('max_deficit','')} | {x.get('group_size','')} {x.get('group_nets','')} | {w.get('kind')} {w.get('at')} {w.get('why', x.get('why',''))} {w.get('sides')} |")
    (OUT / "report.md").write_text("\n".join(L) + "\n")
    s1 = per[1]["SHIFTABLE"]
    br = ">=7 -> core step shift + re-lay" if min(p["SHIFTABLE"] for p in per.values()) >= 7 else ("<=3 -> stop, whole-region problem" if max(p["SHIFTABLE"] for p in per.values()) <= 3 else "4-6 -> table for the lead")
    (OUT / "call.md").write_text(f"# E545 call (informational)\nSHIFTABLE of 13 per run: { {r: per[r]['SHIFTABLE'] for r in per} }; CASCADE { {r: per[r]['CASCADE'] for r in per} }; STUCK { {r: per[r]['STUCK'] for r in per} }.\nBranch: {br}\nCaveats: board edge ignored; longitudinal re-check of shifted wires not done; slack counts window end (4 mm) as open.\n")
    print(json.dumps(per))


main()
