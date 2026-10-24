"""E062 step 1: hardness table from boards that carry copper (the designers' routed boards).

usage: python3 -m router.learn.difficulty.hardness [--only <substr>]
Boards: data/boards/<id>/reference.kicad_pcb (manifest ids). Connection = MST edge over a net's pad centres, as E060
(build.table gives the E060 features). Added per connection, from the routed copper: detour (shortest copper path
between the two pads / straight line; None when joined only through a zone or not at all), vias on that path, and
dens (other-net pads within 5 mm of the midpoint, from build.table). Source: "synthetic" for synth-planted-* family (a
generator planted the copper), else "designer". Writes runs/builder/e062/hardness.jsonl (one line per board) and prints
one JSON summary.
"""
import heapq
import json
import math
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from eval import connectivity as conn  # noqa: E402
from router.learn.difficulty import build  # noqa: E402

OUT = ROOT / "runs/builder/e062"
_DUMP = """
import sys, json, pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
tr = []
for t in b.GetTracks():
    c = t.GetClass()
    if c == "PCB_VIA":
        p = t.GetPosition(); tr.append(["v", t.GetNetname(), p.x/1e6, p.y/1e6, p.x/1e6, p.y/1e6, ""])
    else:
        a = t.GetStart(); e = t.GetEnd()
        tr.append(["t", t.GetNetname(), a.x/1e6, a.y/1e6, e.x/1e6, e.y/1e6, b.GetLayerName(t.GetLayer())])
pads = []
for p in b.GetPads():
    if p.GetNetname() == "":
        continue
    s = p.GetSize(); pos = p.GetPosition()
    pads.append([p.GetParentFootprint().GetReference(), p.GetNumber(), p.GetNetname(), pos.x/1e6, pos.y/1e6,
                 max(s.x, s.y)/2e6, 1 if p.IsOnLayer(pcbnew.F_Cu) else 0, 1 if p.IsOnLayer(pcbnew.B_Cu) else 0,
                 1 if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH else 0])
print(json.dumps(dict(tracks=tr, pads=pads)))
"""
Q = 0.02  # mm, endpoint snap


def dump(board):
    r = subprocess.run([conn.KICAD_PYTHON, "-c", _DUMP, str(board)], capture_output=True, text=True, timeout=300)
    if not r.stdout.strip():
        raise RuntimeError(r.stderr[-300:])
    return json.loads(r.stdout.strip().splitlines()[-1])


def key(x, y, layer):
    return (round(x / Q), round(y / Q), layer)


def path_stats(tracks, pads, a, b, net):
    """Dijkstra over this net's copper graph from pad a to pad b: (length mm, vias) or None."""
    adj = {}

    def edge(u, v, w, via):
        adj.setdefault(u, []).append((v, w, via))
        adj.setdefault(v, []).append((u, w, via))

    pts = {}
    for k, n, x1, y1, x2, y2, lay in tracks:
        if n != net:
            continue
        if k == "v":
            for L in ("F.Cu", "B.Cu"):
                pts.setdefault(L, []).append((x1, y1, key(x1, y1, L)))
            edge(key(x1, y1, "F.Cu"), key(x1, y1, "B.Cu"), 0.0, 1)
        else:
            u, v = key(x1, y1, lay), key(x2, y2, lay)
            edge(u, v, math.hypot(x2 - x1, y2 - y1), 0)
            pts.setdefault(lay, []).extend([(x1, y1, u), (x2, y2, v)])
    ends = []
    for p in (a, b):
        node = ("pad", p[0], p[1])
        for L, on in (("F.Cu", p[6]), ("B.Cu", p[7])):
            if not on:
                continue
            if p[8]:  # through pad joins both layers
                pass
            for x, y, kk in pts.get(L, []):
                if math.hypot(x - p[3], y - p[4]) <= p[5] + 0.05:
                    edge(node, kk, 0.0, 0)
        ends.append(node)
    dist = {ends[0]: (0.0, 0)}
    pq = [(0.0, 0, 0, ends[0])]
    n = 0
    while pq:
        d, v, _, u = heapq.heappop(pq)
        if u == ends[1]:
            return d, v
        if dist.get(u, (1e18, 0))[0] < d:
            continue
        for w, c, via in adj.get(u, []):
            nd = d + c
            if nd < dist.get(w, (1e18, 0))[0]:
                dist[w] = (nd, v + via)
                n += 1
                heapq.heappush(pq, (nd, v + via, n, w))
    return None


def board_rows(path):
    d = dump(path)
    pads_all = d["pads"]
    pads = [p[:7] for p in pads_all]  # ref, num, net, x, y, minsize, thru (build wants this layout)
    bd = {"pads": [[p[0], p[1], p[2], p[3], p[4], p[5] * 2, p[8]] for p in pads_all], "clearance": 0.2, "width": 0.25,
          "layers": 2}
    rows = build.table(bd)
    by = {(p[0], p[1], p[2]): p for p in pads_all}
    for r in rows:
        a = by[(r["a"][0], r["a"][1], r["net"])]
        b = by[(r["b"][0], r["b"][1], r["net"])]
        ps = path_stats(d["tracks"], pads_all, a, b, r["net"])
        straight = math.dist((a[3], a[4]), (b[3], b[4]))
        r["detour"] = round(ps[0] / straight, 3) if ps and straight > 0.01 else None
        r["vias"] = ps[1] if ps else None
        r["routed"] = ps is not None
    return rows


def main():
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else ""
    OUT.mkdir(parents=True, exist_ok=True)
    res = {"boards": 0, "connections": 0, "failed": [], "designer_boards": 0, "synthetic_boards": 0}
    with open(OUT / "hardness.jsonl", "w") as fh:
        for line in open(ROOT / "data/manifest.jsonl"):
            m = json.loads(line)
            ref = ROOT / "data/boards" / m["id"] / "reference.kicad_pcb"
            if only not in m["id"] or not ref.exists():
                continue
            try:
                rows = board_rows(ref)
            except Exception as e:  # noqa: BLE001
                res["failed"].append([m["id"], str(e)[:60]])
                continue
            src = "synthetic" if str(m.get("family", "")).startswith("synth") else "designer"
            fh.write(json.dumps({"board": m["id"], "source": src, "features": build.FEATURES, "rows": rows}) + "\n")
            res["boards"] += 1
            res["connections"] += len(rows)
            res["designer_boards" if src == "designer" else "synthetic_boards"] += 1
    res["failed"] = res["failed"][:5]
    print(json.dumps(res))


if __name__ == "__main__":
    main()
