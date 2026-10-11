"""pcb-bsz: static columns of a placed board (mm): edge gap of a part's pads, part-to-part distances, HPWL.
usage: python3 scripts/bsz_static.py BOARD.kicad_pcb FIXED.json  -> one JSON line (KiCad python via router.place.pcb_ops)
Columns: U2_edge (min over pads of U2 of the distance of the pad centre to the outline), U3-U2, P9-U2, R17-U6, R18-U6
(min distance between pad centres of the two parts), hpwl (over all nets with >= 2 pads, pad centres)."""
import json
import math
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from router.place import pcb_ops  # noqa: E402

PAIRS = [("U3", "U2"), ("P9", "U2"), ("R17", "U6"), ("R18", "U6"), ("R14", "U6"), ("R8", "U3"), ("U6", "P1")]


def seg_d(p, a, b):
    ax, ay, bx, by = a[0], a[1], b[0], b[1]
    dx, dy = bx - ax, by - ay
    t = 0.0 if dx == dy == 0 else max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(p[0] - ax - t * dx, p[1] - ay - t * dy)


def statics(board, fixed_json):
    d0 = pcb_ops.dump(board, fixed_json)
    allfix = dict(fixed=[dict(uuid=p["uuid"]) for p in d0["parts"]])
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(allfix, f)
    d = pcb_ops.dump(board, f.name)
    pads = {}
    for p in d["parts"]:
        pads.setdefault(p["ref"], []).extend((x, y) for _, x, y in p["pads"])
    segs = [(r[i], r[(i + 1) % len(r)]) for r in d["area"] for i in range(len(r))]

    def edge(pt):
        return min(seg_d(pt, a, b) for a, b in segs)

    out = {}
    for ref in ("U2", "U3", "U6"):
        if ref in pads:
            out[ref + "_edge"] = round(min(edge(pt) for pt in pads[ref]), 2)
    for a, b in PAIRS:
        if a in pads and b in pads:
            out[f"{a}-{b}"] = round(min(math.hypot(p[0] - q[0], p[1] - q[1]) for p in pads[a] for q in pads[b]), 2)
    nets = {}
    for p in d["parts"]:
        for n, x, y in p["pads"]:
            nets.setdefault(n, []).append((x, y))
    out["hpwl"] = round(sum(max(x for x, _ in v) - min(x for x, _ in v) + max(y for _, y in v) - min(y for _, y in v)
                            for v in nets.values() if len(v) >= 2), 1)
    return out


if __name__ == "__main__":
    print(json.dumps(statics(sys.argv[1], sys.argv[2])))
