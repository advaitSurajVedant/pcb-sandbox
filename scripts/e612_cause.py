"""E612 step 2: cause test on the failing control legs (same 40 legs per board as e612_legs.py).
Per failing leg: (a) cells of the leg's ORIGINAL geometry that the tool's grid blocks, by nearest foreign object class;
(b) pad entry cells empty?; (c) search with MAX_EXPAND raised. Also found rate by leg length for all control legs.
Usage: uv run python scripts/e612_cause.py [board-substring] -> runs/e612/cause_<board>.json"""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e611_legs as E  # noqa: E402
import e612_legs as L  # noqa: E402
from e611_legs import A, MF, mst, strip_keys  # noqa: E402

BINS = [(0, 10), (10, 30), (30, 60), (60, 1e9)]


def d_seg(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = 0 if dx == dy == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def blocker(rb, ni, x, y, layer):
    best = ("none<3mm", 3.0)
    for p in rb["pads"]:
        if p[7] != ni and (p[6] & (1 << layer)):
            d = math.hypot(p[0] - x, p[1] - y) - max(p[2], p[3]) / 2
            if d < best[1]:
                best = ("pad", d)
    for t in rb["tracks"]:
        if t[6] != ni and t[5] == layer:
            d = d_seg(x, y, t[0], t[1], t[2], t[3]) - t[4] / 2
            if d < best[1]:
                best = ("track", d)
    for v in rb["vias"]:
        if v[4] != ni:
            d = math.hypot(v[0] - x, v[1] - y) - v[2] / 2
            if d < best[1]:
                best = ("via", d)
    return best[0]


def run(name, routed, inp):
    rb = A.parse_board(str(routed))
    txt = Path(routed).read_text()
    nid = {nm.replace('\\"', '"'): int(i) for i, nm in re.findall(r'^\s*\(net (\d+) "((?:[^"\\]|\\.)*)"\)', txt, re.M)}
    legs = []
    for ni, n in enumerate(rb["nets"]):
        if not n or A._is_power(n):
            continue
        for lg in E.legs_of(rb, ni):
            if not lg["vias"] and lg["tracks"] and len(lg["pads"]) >= 2:
                legs.append((ni, lg))
    step = max(1, len(legs) // L.NMAX)
    legs = legs[::step][:L.NMAX]
    work = L.OUT / name
    rows = []
    for ni, lg in legs:
        n = rb["nets"][ni]
        keys = {("t", t[0], t[1], t[2], t[3], rb["layers"][t[5]], nid[n]) for t in lg["tracks"]}
        stripped, rm = strip_keys(txt, keys)
        base = work / "base.kicad_pcb"
        base.write_text(stripped)
        F = MF.Finisher(base, inp)
        k = F.idx.get(n)
        ws = sorted(t[4] for t in rb["tracks"] if t[6] == ni)
        w = math.ceil(ws[len(ws) // 2] * 1000 - 1e-6) / 1000
        pads = lg["pads"]
        mm = sum(math.hypot(t[0] - t[2], t[1] - t[3]) for t in lg["tracks"])
        row = {"net": n, "len": round(mm, 1), "tracks": len(lg["tracks"]), "w": w}

        def laid(maxexp=None):
            old = MF.MAX_EXPAND
            if maxexp:
                MF.MAX_EXPAND = maxexp
            try:
                for i, j in mst([(p[0], p[1]) for p in pads]):
                    o = {"net": n, "a": (pads[i][0], pads[i][1]), "b": (pads[j][0], pads[j][1]), "width": w}
                    r = F.lay(o, None, via_cost=1e6)
                    if not r or r["vias"]:
                        return False
                    F.paint(k, r["w"], r["segs"], r["vias"])
                return True
            except Exception:  # noqa: BLE001
                return False
            finally:
                MF.MAX_EXPAND = old
        row["found"] = laid()
        if not row["found"]:
            F = MF.Finisher(base, inp)   # fresh grid (paint of partial legs)
            gr = F.grid(w)
            col, cls, tot = 0, {}, 0
            for t in lg["tracks"]:
                nstep = max(1, int(math.hypot(t[0] - t[2], t[1] - t[3]) / (gr.g / 2)))
                for s in range(nstep + 1):
                    x, y = t[0] + (t[2] - t[0]) * s / nstep, t[1] + (t[3] - t[1]) * s / nstep
                    cy, cx = gr.cell(x, y)
                    tot += 1
                    if not (0 <= cy < gr.H and 0 <= cx < gr.W):
                        c = "outside"
                    elif gr.full[t[5]][cy, cx] in (0, k):
                        continue
                    else:
                        c = blocker(rb, ni, x, y, t[5])
                    col += 1
                    cls[c] = cls.get(c, 0) + 1
            row.update(grid_g=round(gr.g, 3), samples=tot, collide=col, classes=cls,
                       entry_empty=[not F._cells(gr, p, k) for p in pads].count(True))
            F = MF.Finisher(base, inp)
            row["found_bigcap"] = laid(10 ** 8)
        rows.append(row)
        print(name[:8], row["net"], row["len"], row["found"], row.get("collide"), row.get("classes"), row.get("found_bigcap"), flush=True)
    return rows


def main():
    sel = sys.argv[1:]
    for name, r, i, d in E.boards():
        if not any(s in name for s in ("P8000", "tiny-8088", "srambo")) or (sel and not any(s in name for s in sel)):
            continue
        rows = run(name, r, i)
        (L.OUT / ("cause_" + name + ".json")).write_text(json.dumps(rows, indent=1))


if __name__ == "__main__":
    main()
