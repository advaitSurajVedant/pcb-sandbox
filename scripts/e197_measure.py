"""E197 step 1 measure (run with /usr/bin/python3): how a routed board's wires leave the long pin rows found by e197_stubs.
usage: python3 scripts/e197_measure.py <stubs_raw.json> <name=board.kicad_pcb> [...]  -> prints one JSON line per board; per-row in out file
Per pad: first 1 mm of the wire from the pad centre (walk same-net tracks joined end to end) points within 20 degrees of
the row's perpendicular (away from the part); pad has a same-net via within 1 mm of its centre."""
import json
import math
import sys
from pathlib import Path

import pcbnew

MM = 1e6


def load(path):
    b = pcbnew.LoadBoard(str(path))
    tr, vias = [], []
    for t in b.GetTracks():
        if t.GetClass() == "PCB_VIA":
            vias.append((t.GetPosition().x / MM, t.GetPosition().y / MM, t.GetNetname()))
        elif t.GetClass() == "PCB_TRACK":
            tr.append((t.GetStart().x / MM, t.GetStart().y / MM, t.GetEnd().x / MM, t.GetEnd().y / MM, t.GetNetname()))
    return tr, vias


def near(a, b, tol=0.06):
    return abs(a[0] - b[0]) < tol and abs(a[1] - b[1]) < tol


def first_mm(tr, pt, net, d, limit=1.0):
    """walk wires of `net` from pt; returns (leaves_straight, any_wire). Of several wires at the pad the best aligned one."""
    best = None
    for s in tr:
        if s[4] != net:
            continue
        for a, b in (((s[0], s[1]), (s[2], s[3])), ((s[2], s[3]), (s[0], s[1]))):
            if near(a, pt):
                vx, vy = b[0] - a[0], b[1] - a[1]
                n = math.hypot(vx, vy)
                if n < 1e-6:
                    continue
                cosang = (vx * d[0] + vy * d[1]) / n
                # a short first segment (< limit): follow the next one, take the worse alignment
                ok = cosang >= math.cos(math.radians(20))
                if n < limit - 1e-3:
                    nxt = [t for t in tr if t is not s and t[4] == net and (near((t[0], t[1]), b) or near((t[2], t[3]), b))]
                    for t in nxt:
                        c0 = (t[0], t[1]) if near((t[0], t[1]), b) else (t[2], t[3])
                        c1 = (t[2], t[3]) if c0 == (t[0], t[1]) else (t[0], t[1])
                        wx, wy = c1[0] - c0[0], c1[1] - c0[1]
                        m = math.hypot(wx, wy)
                        if m > 1e-6 and (wx * d[0] + wy * d[1]) / m < math.cos(math.radians(20)):
                            ok = False
                if best is None or cosang > best[0]:
                    best = (cosang, ok)
    return (best[1], True) if best else (False, False)


def measure(rows, tr, vias):
    out, tot = [], dict(pads=0, wired=0, straight=0, via_near=0)
    for r in rows:
        d = r["dir"]
        row = dict(footprint=r["footprint"], axis=r["axis"], pads=len(r["pads"]), wired=0, straight=0, via_near=0)
        for p in r["pads"]:
            pt = (p["x"], p["y"])
            ok, wired = first_mm(tr, pt, p["net"], d)
            row["wired"] += wired
            row["straight"] += ok
            row["via_near"] += any(n == p["net"] and math.hypot(x - pt[0], y - pt[1]) <= 1.0 for x, y, n in vias)
        out.append(row)
        for k in tot:
            tot[k] += row.get(k, 0) if k != "pads" else row["pads"]
    return out, tot


def main():
    rep = json.load(open(sys.argv[1]))
    res = {}
    for a in sys.argv[2:]:
        name, path = a.split(",", 1)
        tr, vias = load(path)
        rows, tot = measure(rep["rows"], tr, vias)
        tot["straight_share_of_wired"] = round(tot["straight"] / max(tot["wired"], 1), 3)
        tot["via_near_share"] = round(tot["via_near"] / max(tot["pads"], 1), 3)
        res[name] = dict(total=tot, rows=rows)
        print(name, json.dumps(tot))
    Path(sys.argv[1]).with_name("escape_numbers.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
