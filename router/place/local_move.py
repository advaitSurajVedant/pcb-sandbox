"""pcb-4wt8 step 1: local 180-degree move of the parts at the open ends of a routed board (default off; only the
scripts/place_v12_step1.py driver calls it). Runs under KiCad's /usr/bin/python3 (pcbnew 9.0.8).

usage: local_move.py <routed.kicad_pcb> <placed.kicad_pcb> <fixed.json> <pairs json [[net,ua,ub]..]> <outdir>
For each open connection (a DRC unconnected pair of the routed board, items ua/ub), the end parts are the free,
non-connector parts among the pads of the two islands. A part is a candidate only if rotating it 180 degrees about
its origin lowers the crossings of the minimum-spanning airwires of its nets (segments between pads of one net,
against all airwires of other nets). Lowest pad count first, at most MAXP parts a board. Writes
outdir/cand-<ref>.kicad_pcb (one rotated part each) and prints one JSON line:
{"cands": [{"ref","pads","net","before","after"}], "skipped": [...]}."""
import json
import math
import sys

import pcbnew

MAXP = 4
CONN = ("J", "P", "CN", "X", "H", "USB", "TP", "MH")


def is_conn(ref):
    return ref.rstrip("0123456789").upper() in CONN


def mst(pts):
    n = len(pts)
    if n < 2:
        return []
    inn, edges = {0}, []
    d = {i: (math.dist(pts[0], pts[i]), 0) for i in range(1, n)}
    while len(inn) < n:
        j = min(d, key=lambda i: d[i][0])
        edges.append((pts[d[j][1]], pts[j]))
        inn.add(j)
        del d[j]
        for i in d:
            w = math.dist(pts[j], pts[i])
            if w < d[i][0]:
                d[i] = (w, j)
    return edges


def seg_x(a, b, c, e):
    def o(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    if a in (c, e) or b in (c, e):
        return False
    return o(a, b, c) * o(a, b, e) < 0 and o(c, e, a) * o(c, e, b) < 0


def wires(board):
    by = {}
    for p in board.GetPads():
        n = p.GetNetname()
        if n:
            by.setdefault(n, set()).add((p.GetPosition().x / 1e6, p.GetPosition().y / 1e6))
    return {n: mst(sorted(v)) for n, v in by.items()}


def crossings(board, nets):
    w = wires(board)
    c = 0
    for n in nets:
        for e in w.get(n, []):
            for m, es in w.items():
                if m == n:
                    continue
                c += sum(1 for f in es if seg_x(e[0], e[1], f[0], f[1]))
    return c


def main():
    routed_p, placed_p, fixed_p, pairs, outdir = sys.argv[1:6]
    if len(sys.argv) > 6:  # apply mode: rotate the named refs, write outdir/moved.kicad_pcb
        ab = pcbnew.LoadBoard(placed_p)
        for f in ab.GetFootprints():
            if f.GetReference() in json.loads(sys.argv[6]):
                f.Rotate(f.GetPosition(), pcbnew.EDA_ANGLE(180, pcbnew.DEGREES_T))
        pcbnew.SaveBoard(outdir + "/moved.kicad_pcb", ab)
        print(json.dumps({"moved": json.loads(sys.argv[6])}))
        return
    pairs = json.loads(pairs)
    fixed = {f["uuid"] for f in json.load(open(fixed_p))["fixed"]}
    rb = pcbnew.LoadBoard(routed_p)
    conn = rb.GetConnectivity()
    items = {it.m_Uuid.AsString(): it for it in list(rb.GetTracks()) + list(rb.GetPads())}

    def island_refs(it):
        seen, q, refs = {it.m_Uuid.AsString()}, [it], set()
        while q:
            x = q.pop()
            if isinstance(x, pcbnew.PAD):
                refs.add(x.GetParentFootprint().GetReference())
            try:
                nb = list(conn.GetConnectedTracks(x)) + list(conn.GetConnectedPads(x))
            except Exception:
                nb = []
            for y in nb:
                k = y.m_Uuid.AsString()
                if k not in seen:
                    seen.add(k)
                    q.append(y)
        return refs

    pb = pcbnew.LoadBoard(placed_p)
    fps = {f.GetReference(): f for f in pb.GetFootprints()}
    want = {}
    for net, ua, ub in pairs:
        for u in (ua, ub):
            it = items.get(u)
            for r in (island_refs(it) if it is not None else []):
                f = fps.get(r)
                if f is None or f.m_Uuid.AsString() in fixed or is_conn(r) or f.IsLocked():
                    continue
                want.setdefault(r, net)
    order = sorted(want, key=lambda r: (len(list(fps[r].Pads())), r))
    cands, skipped = [], []
    for r in order:
        f = fps[r]
        nets = {p.GetNetname() for p in f.Pads() if p.GetNetname()}
        before = crossings(pb, nets)
        f.Rotate(f.GetPosition(), pcbnew.EDA_ANGLE(180, pcbnew.DEGREES_T))
        after = crossings(pb, nets)
        if after < before and len(cands) < MAXP:
            pcbnew.SaveBoard(outdir + "/cand-" + r + ".kicad_pcb", pb)
            cands.append({"ref": r, "pads": len(list(f.Pads())), "net": want[r], "before": before, "after": after})
        else:
            skipped.append({"ref": r, "before": before, "after": after})
        f.Rotate(f.GetPosition(), pcbnew.EDA_ANGLE(180, pcbnew.DEGREES_T))
    print(json.dumps({"cands": cands, "skipped": skipped[:12]}))


main()
