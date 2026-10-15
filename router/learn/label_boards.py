"""pcb-eun4 step 1: label the designers' routed boards (groups, via clusters, nesting order).

usage: python3 -m router.learn.label_boards [out_dir] [--limit N]
Reads eval/suites/{dev-v2,place-v2}.json; designer board runs/fixtures/<id minus 'pcbench__'>/raw.kicad_pcb.
Writes <out_dir>/<suite>/<id>.json (one record per board) and <out_dir>/ranking.json. Prints one JSON summary.
Units mm. c = min copper clearance from the staged e9 input.kicad_dru (a clearance constraint), else the
board's own default netclass clearance, else 0.2.
Side by side: segments of two different nets, same layer, parallel within 3 deg, edge gap <= 1.25 c,
summed overlap length per (net pair, layer) >= 3 mm. Groups = connected sets of nets through such pairs.
Order: nets of a group sorted by perpendicular offset, listed from the side nearest the board centre outward
(proxy for "inner wire first"; a bend's true inner side is not known from straight segments alone).
"""
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parents[2]
NM = 1e6
MIN_LEN, ANG, GAP_X, VIA_R = 3.0, 3.0, 1.25, 1.5


def fixture_path(bid):
    for cand in (bid, bid.removeprefix("pcbench__")):
        p = ROOT / "runs/fixtures" / cand / "raw.kicad_pcb"
        if p.exists():
            return p
    return None


def clearance(board, suite, bid):
    dru = ROOT / "runs/referee/pcb-mrxc/rs" / suite / bid / "input.kicad_dru"
    if dru.exists():
        vals = [float(m) for m in re.findall(r"constraint clearance \(min ([0-9.]+)mm\)", dru.read_text())]
        if vals:
            return min(vals), "dru"
    try:
        return board.GetDesignSettings().m_NetSettings.GetDefaultNetclass().GetClearance() / NM, "board"
    except Exception:
        return 0.2, "default"


class UF:
    def __init__(self):
        self.p = {}

    def f(self, x):
        self.p.setdefault(x, x)
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def u(self, a, b):
        self.p[self.f(a)] = self.f(b)


def label(path, suite, bid):
    b = pcbnew.LoadBoard(str(path))
    c, csrc = clearance(b, suite, bid)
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
            n = pd.GetNetname()
            if n:
                pads[n] += 1
    connections = sum(max(0, k - 1) for k in pads.values())
    bb = b.GetBoardEdgesBoundingBox()
    cx, cy = (bb.GetCenter().x / NM, bb.GetCenter().y / NM) if bb.GetWidth() else (0, 0)

    # bucket segments on 2 mm cells for neighbour search
    cell = 2.0
    grid = defaultdict(list)
    for i, s in enumerate(segs):
        x0, x1 = sorted((s[0], s[2]))
        y0, y1 = sorted((s[1], s[3]))
        r = 1.25 * c + s[4]
        for gx in range(int((x0 - r) // cell), int((x1 + r) // cell) + 1):
            for gy in range(int((y0 - r) // cell), int((y1 + r) // cell) + 1):
                grid[(gx, gy)].append(i)
    seen, acc = set(), defaultdict(lambda: [0.0, 0.0, 0.0, 0.0, 0.0])  # len, sum off a->b, n(mid), mx, my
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
                if lb < 1e-6:
                    continue
                vx, vy = (s[2] - s[0]) / lb, (s[3] - s[1]) / lb
                cosang = abs(ux * vx + uy * vy)
                if cosang < math.cos(math.radians(ANG)):
                    continue
                # perpendicular offset of b relative to a (normal n = (-uy, ux))
                nx, ny = -uy, ux
                d0 = (s[0] - a[0]) * nx + (s[1] - a[1]) * ny
                d1 = (s[2] - a[0]) * nx + (s[3] - a[1]) * ny
                if d0 * d1 < 0:
                    continue
                d = (d0 + d1) / 2
                gap = abs(d) - (a[4] + s[4]) / 2
                if gap > GAP_X * c:
                    continue
                t0 = (s[0] - a[0]) * ux + (s[1] - a[1]) * uy
                t1 = (s[2] - a[0]) * ux + (s[3] - a[1]) * uy
                ov = min(la, max(t0, t1)) - max(0.0, min(t0, t1))
                if ov <= 0:
                    continue
                key = (a[6], s[6], a[5]) if a[6] < s[6] else (s[6], a[6], a[5])
                r = acc[key]
                r[0] += ov
                r[3] += (a[0] + a[2]) / 2
                r[4] += (a[1] + a[3]) / 2
                r[2] += 1
    pairs = {k: v for k, v in acc.items() if v[0] >= MIN_LEN}
    uf = UF()
    for (n1, n2, ly) in pairs:
        uf.u((n1, ly), (n2, ly))
    members = defaultdict(set)
    for (n1, n2, ly) in pairs:
        members[uf.f((n1, ly))].update([n1, n2])
    # per net mean midpoint (from its segments) for ordering
    ctr = defaultdict(lambda: [0.0, 0.0, 0.0])
    for s in segs:
        L = math.hypot(s[2] - s[0], s[3] - s[1])
        m = ctr[(s[6], s[5])]
        m[0] += L * (s[0] + s[2]) / 2
        m[1] += L * (s[1] + s[3]) / 2
        m[2] += L
    groups = []
    for root, nets in members.items():
        ly = root[1]
        pts = {n: (ctr[(n, ly)][0] / ctr[(n, ly)][2], ctr[(n, ly)][1] / ctr[(n, ly)][2]) for n in nets
               if ctr[(n, ly)][2] > 0}
        order = sorted(pts, key=lambda n: math.hypot(pts[n][0] - cx, pts[n][1] - cy))
        length = sum(v[0] for k, v in pairs.items() if k[2] == ly and k[0] in nets and k[1] in nets)
        groups.append({"layer": b.GetLayerName(ly), "nets": order, "side_by_side_mm": round(length, 2)})
    groups.sort(key=lambda g: -g["side_by_side_mm"])
    # via clusters
    vu = UF()
    for i, v in enumerate(vias):
        vu.f(i)
    for i in range(len(vias)):
        for j in range(i + 1, len(vias)):
            if math.hypot(vias[i][0] - vias[j][0], vias[i][1] - vias[j][1]) <= VIA_R:
                vu.u(i, j)
    cl = defaultdict(list)
    for i in range(len(vias)):
        cl[vu.f(i)].append(i)
    clusters = [{"n": len(m), "nets": sorted({vias[i][2] for i in m}),
                 "at": [round(sum(vias[i][0] for i in m) / len(m), 2), round(sum(vias[i][1] for i in m) / len(m), 2)]}
                for m in cl.values() if len(m) >= 2]
    return {"board": bid, "suite": suite, "clearance_mm": c, "clearance_src": csrc, "pads": sum(pads.values()),
            "connections": connections, "nets": len(pads), "segments": len(segs), "vias": len(vias),
            "side_by_side_pairs": len(pairs), "side_by_side_mm": round(sum(v[0] for v in pairs.values()), 2),
            "groups": groups, "via_clusters": clusters}


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    out = Path(args[0]) if args else ROOT / "runs/builder/pcb-eun4"
    lim = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else 10**9
    recs, miss, n = [], [], 0
    for suite in ("dev-v2", "place-v2"):
        (out / suite).mkdir(parents=True, exist_ok=True)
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
            except Exception as e:  # keep going; record
                miss.append(f"{bd['id']}: {type(e).__name__} {e}")
                continue
            (out / suite / f"{bd['id']}.json").write_text(json.dumps(r))
            recs.append(r)
    dev = [r for r in recs if r["suite"] == "dev-v2"]
    dev.sort(key=lambda r: (-r["side_by_side_mm"], -len(r["groups"])))
    rank = [{"rank": i + 1, "board": r["board"], "side_by_side_mm": r["side_by_side_mm"],
             "groups": len(r["groups"]), "pads": r["pads"], "v27_candidate": i < 10} for i, r in enumerate(dev)]
    (out / "ranking.json").write_text(json.dumps(rank, indent=1))
    print(json.dumps({"labelled": len(recs), "missing": len(miss), "miss_head": miss[:3],
                      "top3": [(r["board"], r["side_by_side_mm"], r["groups"]) for r in rank[:3]]}))


if __name__ == "__main__":
    main()
