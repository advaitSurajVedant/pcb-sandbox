"""E060 step 1: per-board tables of connections with features and labels, from the stored runs.

usage: python3 -m router.learn.difficulty.build [--only <board-substring>]
Connection = one edge of the minimum spanning tree over a net's pads on the input board (pad centres).
Features: see FEATURES. Label: a connection is open in a run when its two pads are in different copper groups of the
run's routed board (eval.connectivity.clusters). champ_open/champ_n: the champion's (Router v40, e11 runs r1..r3)
runs; ver_open/ver_n: all stored dev-v2-rs2 runs of every router version. Tables: tables/<board>.json.
"""
import json
import math
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from eval import connectivity as conn  # noqa: E402

OUT = Path(__file__).resolve().parent
EVAL = ROOT / "runs/eval"
SET = "dev-v2-rs2"
CHAMP = ["fr-keepout@v40-e11-r1", "fr-keepout@v40-e11-r2", "fr-keepout@v40-e11-r3"]
FEATURES = ["dist", "n_pads_net", "pitch_a", "pitch_b", "pad_a", "pad_b", "thru_a", "thru_b", "clearance", "width",
            "crossings", "density", "n_pads", "layers"]

_DUMP = """
import sys, json, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); ds = b.GetDesignSettings(); nc = ds.m_NetSettings.GetDefaultNetclass()
pads = []
for p in b.GetPads():
    if p.GetNetname() == "":
        continue
    s = p.GetSize(); pos = p.GetPosition()
    pads.append([p.GetParentFootprint().GetReference(), p.GetNumber(), p.GetNetname(),
                 pos.x / 1e6, pos.y / 1e6, min(s.x, s.y) / 1e6, 1 if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH else 0])
print(json.dumps(dict(pads=pads, clearance=nc.GetClearance() / 1e6, width=nc.GetTrackWidth() / 1e6,
                      layers=b.GetCopperLayerCount())))
"""


def dump(board):
    r = subprocess.run([conn.KICAD_PYTHON, "-c", _DUMP, str(board)], capture_output=True, text=True, timeout=300)
    if not r.stdout.strip():
        raise RuntimeError(r.stderr[-300:])
    return json.loads(r.stdout.strip().splitlines()[-1])


def mst(pts):
    """Prim over indices; edges (i, j)."""
    n = len(pts)
    if n < 2:
        return []
    best = {j: (math.dist(pts[0], pts[j]), 0) for j in range(1, n)}
    out = []
    while best:
        j = min(best, key=lambda k: best[k][0])
        out.append((best[j][1], j))
        del best[j]
        for k in best:
            d = math.dist(pts[j], pts[k])
            if d < best[k][0]:
                best[k] = (d, j)
    return out


def ccw(a, b, c):
    return (c[1] - a[1]) * (b[0] - a[0]) - (b[1] - a[1]) * (c[0] - a[0])


def cross(p, q, r, s):
    return ccw(p, r, s) * ccw(q, r, s) < 0 and ccw(p, q, r) * ccw(p, q, s) < 0


def nearest_other(pads, i):
    xi, yi, ni = pads[i][3], pads[i][4], pads[i][2]
    return min([math.hypot(p[3] - xi, p[4] - yi) for p in pads if p[2] != ni] or [99.0])


def table(d):
    pads = d["pads"]
    nets = {}
    for i, p in enumerate(pads):
        nets.setdefault(p[2], []).append(i)
    edges = []
    for net, idx in nets.items():
        for a, b in mst([(pads[i][3], pads[i][4]) for i in idx]):
            edges.append((idx[a], idx[b], net, len(idx)))
    segs = [((pads[a][3], pads[a][4]), (pads[b][3], pads[b][4]), net) for a, b, net, _ in edges]
    rows = []
    for k, (a, b, net, npn) in enumerate(edges):
        p, q, _ = segs[k]
        mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
        cr = sum(1 for (r, s, n2) in segs if n2 != net and cross(p, q, r, s))
        dens = sum(1 for x in pads if x[2] != net and math.hypot(x[3] - mx, x[4] - my) < 5.0)
        rows.append({"a": [pads[a][0], pads[a][1]], "b": [pads[b][0], pads[b][1]], "net": net,
                     "f": [math.dist(p, q), npn, nearest_other(pads, a), nearest_other(pads, b), pads[a][5], pads[b][5],
                           pads[a][6], pads[b][6], d["clearance"], d["width"], cr, dens, len(pads), d["layers"]]})
    return rows


def groups_of(routed):
    """(ref, num, net) -> copper group index within its net, on the routed board."""
    c = conn.clusters(routed)
    gid = {}
    for net, groups in c["nets"].items():
        for g, members in enumerate(groups):
            for m in members:
                p = c["pads"][m]
                gid[(p["ref"], p["num"], net)] = g
    return gid


def main():
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else ""
    runs = {}
    for vd in sorted(EVAL.glob(f"*/{SET}")):
        for bd in vd.glob("pcbench__*/s0/routed.kicad_pcb"):
            runs.setdefault(bd.parents[1].name, []).append((vd.parent.name, bd))
    (OUT / "tables").mkdir(exist_ok=True)
    stats = {}
    for board in sorted(runs):
        if only not in board:
            continue
        inp = runs[board][0][1].parent / "input.kicad_pcb"
        rows = table(dump(inp))
        for r in rows:
            r.update(champ_open=0, champ_n=0, ver_open=0, ver_n=0)
        for ver, routed in runs[board]:
            try:
                gid = groups_of(routed)
            except Exception:
                continue
            for r in rows:
                ga = gid.get((r["a"][0], r["a"][1], r["net"]))
                gb = gid.get((r["b"][0], r["b"][1], r["net"]))
                if ga is None or gb is None:
                    continue
                o = int(ga != gb)
                r["ver_open"] += o
                r["ver_n"] += 1
                if ver in CHAMP:
                    r["champ_open"] += o
                    r["champ_n"] += 1
        (OUT / "tables" / f"{board}.json").write_text(json.dumps({"board": board, "features": FEATURES, "rows": rows}))
        stats[board] = len(rows)
    print(json.dumps({"boards": len(stats), "connections": sum(stats.values())}))


if __name__ == "__main__":
    main()
