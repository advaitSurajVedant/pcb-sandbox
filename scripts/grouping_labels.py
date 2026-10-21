"""pcb-ldt0 step 1: grouping labels from the designers' copper (never the hidden test).

usage: python3 scripts/grouping_labels.py [--limit N]     (system python3, needs pcbnew; pin CPUs by caller)
Reads eval/suites/{dev-v2,place-v2}.json, runs/fixtures/<id>/raw.kicad_pcb, rule set runs/referee/pcb-mrxc/rs/<suite>/<id>/input.rules.json
(w = min_track_width, c = min_clearance). Writes data/grouping/labels/<id>.json and data/grouping/summary.json.
LABEL rule (lead ruling): two nets are side by side where edge gap < w + 2c (no wire fits between) over a stretch,
same layer, parallel within 3 deg, summed overlap per (net pair, layer) >= 3 mm. Extra field: the stretch at gap <= 1.25 c.
Via spots: vias within 1.5 mm = one spot (single vias kept, n=1); nets sharing it. Order: nets by distance from the board
centre (proxy for inner-first). Straight segments only. Units mm.
"""
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import pcbnew  # noqa: E402

from router.learn.label_boards import UF, fixture_path  # noqa: E402

NM, MIN_LEN, ANG, VIA_R = 1e6, 3.0, 3.0, 1.5


def rules(suite, bid, board):
    p = ROOT / "runs/referee/pcb-mrxc/rs" / suite / bid / "input.rules.json"
    try:
        br = json.load(open(p))["board_rules"]
        return br["min_track_width"]["value"], br["min_clearance"]["value"], "ruleset"
    except Exception:
        ws = [t.GetWidth() / NM for t in board.GetTracks() if t.GetClass() == "PCB_TRACK"]
        return (min(ws) if ws else 0.2), 0.15, "fallback"


def label(path, suite, bid):
    b = pcbnew.LoadBoard(str(path))
    w, c, src = rules(suite, bid, b)
    lane, tight = w + 2 * c, 1.25 * c
    segs, vias = [], []
    for t in b.GetTracks():
        if t.GetClass() == "PCB_VIA":
            p = t.GetPosition()
            vias.append((p.x / NM, p.y / NM, t.GetNetname()))
        elif t.GetClass() == "PCB_TRACK":
            s, e = t.GetStart(), t.GetEnd()
            segs.append((s.x / NM, s.y / NM, e.x / NM, e.y / NM, t.GetWidth() / NM, t.GetLayer(), t.GetNetname()))
    pads = defaultdict(int)
    for fp in b.GetFootprints():
        for pd in fp.Pads():
            if pd.GetNetname():
                pads[pd.GetNetname()] += 1
    bb = b.GetBoardEdgesBoundingBox()
    cx, cy = (bb.GetCenter().x / NM, bb.GetCenter().y / NM) if bb.GetWidth() else (0, 0)
    cell, grid = 2.0, defaultdict(list)
    for i, s in enumerate(segs):
        x0, x1 = sorted((s[0], s[2]))
        y0, y1 = sorted((s[1], s[3]))
        r = lane + s[4]
        for gx in range(int((x0 - r) // cell), int((x1 + r) // cell) + 1):
            for gy in range(int((y0 - r) // cell), int((y1 + r) // cell) + 1):
                grid[(gx, gy)].append(i)
    seen, acc = set(), defaultdict(lambda: [0.0, 0.0])  # lane stretch, tight stretch
    for lst in grid.values():
        for ii, i in enumerate(lst):
            a = segs[i]
            la = math.hypot(a[2] - a[0], a[3] - a[1])
            if la < 1e-6:
                continue
            ux, uy = (a[2] - a[0]) / la, (a[3] - a[1]) / la
            for j in lst[ii + 1:]:
                if (i, j) in seen:
                    continue
                seen.add((i, j))
                s = segs[j]
                if s[6] == a[6] or s[5] != a[5] or not a[6] or not s[6]:
                    continue
                lb = math.hypot(s[2] - s[0], s[3] - s[1])
                if lb < 1e-6 or abs(ux * (s[2] - s[0]) / lb + uy * (s[3] - s[1]) / lb) < math.cos(math.radians(ANG)):
                    continue
                nx, ny = -uy, ux
                d0 = (s[0] - a[0]) * nx + (s[1] - a[1]) * ny
                d1 = (s[2] - a[0]) * nx + (s[3] - a[1]) * ny
                if d0 * d1 < 0:
                    continue
                gap = abs((d0 + d1) / 2) - (a[4] + s[4]) / 2
                if gap >= lane:
                    continue
                t0 = (s[0] - a[0]) * ux + (s[1] - a[1]) * uy
                t1 = (s[2] - a[0]) * ux + (s[3] - a[1]) * uy
                ov = min(la, max(t0, t1)) - max(0.0, min(t0, t1))
                if ov <= 0:
                    continue
                key = (a[6], s[6], a[5]) if a[6] < s[6] else (s[6], a[6], a[5])
                acc[key][0] += ov
                if gap <= tight:
                    acc[key][1] += ov
    pairs = {k: v for k, v in acc.items() if v[0] >= MIN_LEN}
    uf = UF()
    for (n1, n2, ly) in pairs:
        uf.u((n1, ly), (n2, ly))
    members = defaultdict(set)
    for (n1, n2, ly) in pairs:
        members[uf.f((n1, ly))].update([n1, n2])
    ctr = defaultdict(lambda: [0.0, 0.0, 0.0])
    for s in segs:
        L = math.hypot(s[2] - s[0], s[3] - s[1])
        m = ctr[(s[6], s[5])]
        m[0] += L * (s[0] + s[2]) / 2
        m[1] += L * (s[1] + s[3]) / 2
        m[2] += L
    bundles = []
    for root, nets in members.items():
        ly = root[1]
        pts = {n: (ctr[(n, ly)][0] / ctr[(n, ly)][2], ctr[(n, ly)][1] / ctr[(n, ly)][2]) for n in nets if ctr[(n, ly)][2] > 0}
        order = sorted(pts, key=lambda n: math.hypot(pts[n][0] - cx, pts[n][1] - cy))
        ks = [v for k, v in pairs.items() if k[2] == ly and k[0] in nets and k[1] in nets]
        bundles.append({"layer": b.GetLayerName(ly), "nets": order, "stretch_mm": round(sum(v[0] for v in ks), 2),
                        "stretch_1p25c_mm": round(sum(v[1] for v in ks), 2)})
    bundles.sort(key=lambda g: -g["stretch_mm"])
    vu = UF()
    for i in range(len(vias)):
        vu.f(i)
        for j in range(i):
            if math.hypot(vias[i][0] - vias[j][0], vias[i][1] - vias[j][1]) <= VIA_R:
                vu.u(i, j)
    cl = defaultdict(list)
    for i in range(len(vias)):
        cl[vu.f(i)].append(i)
    spots = [{"n": len(m), "nets": sorted({vias[i][2] for i in m}),
              "at": [round(sum(vias[i][0] for i in m) / len(m), 2), round(sum(vias[i][1] for i in m) / len(m), 2)]}
             for m in cl.values()]
    inb = {n for g in bundles for n in g["nets"]}
    tight_b = sum(1 for k, v in pairs.items() if v[1] >= MIN_LEN)
    return {"board": bid, "suite": suite, "w": w, "c": c, "rules_src": src, "pads": sum(pads.values()),
            "nets": len(pads), "vias": len(vias), "bundles": bundles, "via_spots": spots,
            "nets_in_bundle": len(inb), "pairs_tight": tight_b}


def main():
    import os
    os.sched_setaffinity(0, set(range(0, 8)) | set(range(16, 24)))
    lim = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else 10**9
    out = ROOT / "data/grouping/labels"
    out.mkdir(parents=True, exist_ok=True)
    recs, miss, n = [], [], 0
    for suite in ("dev-v2", "place-v2"):
        for bd in json.load(open(ROOT / f"eval/suites/{suite}.json"))["boards"]:
            if n >= lim:
                break
            n += 1
            p = fixture_path(bd["id"])
            if p is None:
                miss.append(bd["id"])
                continue
            try:
                r = label(p, suite, bd["id"])
            except Exception as e:
                miss.append(f"{bd['id']}: {type(e).__name__} {e}")
                continue
            (out / f"{bd['id']}.json").write_text(json.dumps(r))
            recs.append(r)
    nb = [len(r["bundles"]) for r in recs]
    summ = {"boards": len(recs), "missing": len(miss), "miss_head": miss[:3],
            "bundles": sum(nb), "boards_0_bundles_lane_rule": sum(1 for x in nb if x == 0),
            "boards_0_bundles_1p25c_rule": sum(1 for r in recs if not any(g["stretch_1p25c_mm"] >= MIN_LEN for g in r["bundles"])),
            "mean_nets_per_bundle": round(sum(len(g["nets"]) for r in recs for g in r["bundles"]) / max(1, sum(nb)), 2),
            "share_nets_in_bundle": round(sum(r["nets_in_bundle"] for r in recs) / max(1, sum(r["nets"] for r in recs)), 3),
            "via_spots": sum(len(r["via_spots"]) for r in recs),
            "via_spots_shared": sum(1 for r in recs for s in r["via_spots"] if s["n"] >= 2),
            "by_suite": {s: sum(1 for r in recs if r["suite"] == s) for s in ("dev-v2", "place-v2")},
            "rules_fallback": sum(1 for r in recs if r["rules_src"] != "ruleset")}
    (ROOT / "data/grouping/summary.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps(summ))


if __name__ == "__main__":
    main()
