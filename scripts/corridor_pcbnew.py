"""pcb-0rb6 worker: runs under /usr/bin/python3 (pcbnew 9.0.8). Usage: corridor_pcbnew.py <job.json> <out.json>

job: {routed, human, inp, overlay, rows: [{i, net, ua, ub}]}   ua/ub: uuid of the router board's item (pad, track or via)
that sits on each side of one open connection, or null. Writes the overlay board and out.json:
{item0: {...}, rows: [{i, status, path_len, path_vias, added: [uuid], closed}], items: {uuid: [kind, net, router_laid]}}.
status: ok | NO-OVERLAY (item 0 failed; reason in item0) | NO-PATH. Nothing is routed: the paths are the human's own copper.
"""
import heapq
import json
import math
import sys

import pcbnew

TOL = 1000  # nm: 0.001 mm


def nn(s):
    return (s or "").replace("{", "").replace("}", "")


def copper_ids(b):
    n = b.GetCopperLayerCount()
    return [pcbnew.F_Cu] + [pcbnew.In1_Cu + 2 * k for k in range(n - 2)] + [pcbnew.B_Cu]


def kind_of(t):
    ty = t.Type()
    if ty == pcbnew.PCB_VIA_T:
        return "via"
    if ty == pcbnew.PCB_ARC_T:
        return "arc"
    return "seg"


def pt(p):
    return (int(p.x), int(p.y))


def sig_of(t, lidx, k):
    if k == "via":
        return ("via", pt(t.GetPosition()), nn(t.GetNetname()))
    return (k, lidx.get(t.GetLayer(), -1), tuple(sorted([pt(t.GetStart()), pt(t.GetEnd())])), nn(t.GetNetname()))


def pad_key(fp, p):
    return (fp.GetReference(), str(p.GetNumber()))


def seg_dist(p, a, b):
    ax, ay, bx, by, px, py = a[0], a[1], b[0], b[1], p[0], p[1]
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    if L2 == 0:
        return math.hypot(px - ax, py - ay), 0.0
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L2))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy)), t


def island(conn, start_items):
    """BFS over connected tracks/pads from items; returns (set of uuid strings, set of pad objects)."""
    seen, pads, queue = {}, {}, list(start_items)
    while queue:
        it = queue.pop()
        u = it.m_Uuid.AsString()
        if u in seen:
            continue
        seen[u] = it
        if it.Type() == pcbnew.PCB_PAD_T:
            pads[u] = it
        nxt = []
        try:
            nxt += list(conn.GetConnectedTracks(it))
        except Exception:  # noqa: BLE001
            pass
        try:
            nxt += list(conn.GetConnectedPads(it))
        except Exception:  # noqa: BLE001
            pass
        for n in nxt:
            if n.m_Uuid.AsString() not in seen:
                queue.append(n)
    return seen, pads


def main():
    job = json.load(open(sys.argv[1]))
    out = {"item0": {}, "rows": [], "items": {}}
    R = pcbnew.LoadBoard(job["routed"])
    H = pcbnew.LoadBoard(job["human"])
    I = pcbnew.LoadBoard(job["inp"])
    rows = job["rows"]
    nets = sorted({r["net"] for r in rows})
    cr, ch = copper_ids(R), copper_ids(H)
    lidx_r = {l: i for i, l in enumerate(cr)}
    lidx_h = {l: i for i, l in enumerate(ch)}
    # ---- item 0 (b) layer count, (a) pad positions of the nets in question
    fail = None
    if len(cr) != len(ch):
        fail = f"copper layers {len(cr)} vs {len(ch)}"
    rpads, hpads = {}, {}
    for fp in R.GetFootprints():
        for p in fp.Pads():
            rpads.setdefault(pad_key(fp, p), []).append(p)
    for fp in H.GetFootprints():
        for p in fp.Pads():
            hpads.setdefault(pad_key(fp, p), []).append(p)
    allr = [p for v in rpads.values() for p in v]
    if fail is None:
        bad = 0
        missing = 0
        first = ""
        for k, pl in rpads.items():
            for p in pl:
                if nn(p.GetNetname()) not in nets:
                    continue
                if k not in hpads:
                    missing += 1  # pad absent from the human's board (footprint or number): no position to compare
                    continue
                if not any(abs(q.GetPosition().x - p.GetPosition().x) <= TOL and abs(q.GetPosition().y - p.GetPosition().y) <= TOL
                           for q in hpads[k]):
                    bad += 1
                    first = first or str(k)
        if bad:
            fail = f"{bad} pads of the nets sit at another position than on the human's board (first {first})"
    out["item0"] = {"a_b": fail is None, "reason": fail or "", "pads_missing_on_human": locals().get("missing", 0), "layers_r": len(cr), "layers_h": len(ch)}
    # items table of the router board
    isig = {sig_of(t, lidx_r, kind_of(t)) for t in I.GetTracks()}
    for t in R.GetTracks():
        k = kind_of(t)
        out["items"][t.m_Uuid.AsString()] = [k, nn(t.GetNetname()), sig_of(t, lidx_r, k) not in isig]
    for p in allr:
        out["items"][p.m_Uuid.AsString()] = ["pad", nn(p.GetNetname()), False]
    if fail:
        for r in rows:
            out["rows"].append({"i": r["i"], "status": "NO-OVERLAY"})
        json.dump(out, open(sys.argv[2], "w"))
        return
    # ---- human graph per net
    # BuildConnectivity propagates nets between overlapping copper (it rewrote the router's track nets in a toy test):
    # islands are read on a second copy; R itself is saved before any connectivity build.
    R2 = pcbnew.LoadBoard(job["routed"])
    R2.BuildConnectivity()
    conn = R2.GetConnectivity()
    by_uuid = {t.m_Uuid.AsString(): t for t in R2.GetTracks()}
    allr2 = [p for fp in R2.GetFootprints() for p in fp.Pads()]
    for p in allr2:
        by_uuid[p.m_Uuid.AsString()] = p
    graphs = {}

    def graph(net):
        if net in graphs:
            return graphs[net]
        adj = {}
        pieces = {}

        def edge(a, c, w, payload):
            adj.setdefault(a, []).append((c, w, payload))
            adj.setdefault(c, []).append((a, w, payload))

        tr = [t for t in H.GetTracks() if nn(t.GetNetname()) == net]
        nodes_by_layer = {}
        for t in tr:
            if kind_of(t) == "via":
                for li in range(lidx_h.get(t.TopLayer(), 0), lidx_h.get(t.BottomLayer(), len(ch) - 1) + 1):
                    nodes_by_layer.setdefault(li, set()).add(pt(t.GetPosition()))
            else:
                li = lidx_h.get(t.GetLayer(), -1)
                nodes_by_layer.setdefault(li, set()).update([pt(t.GetStart()), pt(t.GetEnd())])
        for t in tr:
            k = kind_of(t)
            if k == "via":
                lo, hi = lidx_h.get(t.TopLayer(), 0), lidx_h.get(t.BottomLayer(), len(ch) - 1)
                pos = pt(t.GetPosition())
                for li in range(lo, hi):
                    edge(("t", pos, li), ("t", pos, li + 1), 0.0, ("via", t, li))
                continue
            li = lidx_h.get(t.GetLayer(), -1)
            s, e = pt(t.GetStart()), pt(t.GetEnd())
            if k == "arc":
                edge(("t", s, li), ("t", e, li), t.GetLength() / 1e6, ("arc", t, None))
                continue
            w = t.GetWidth()
            cuts = [(0.0, s), (1.0, e)]
            for q in nodes_by_layer.get(li, ()):
                if q == s or q == e:
                    continue
                d, u = seg_dist(q, s, e)
                if d <= max(TOL, w / 2) and 0 < u < 1:
                    cuts.append((u, q))
            cuts.sort()
            for (u0, a), (u1, c) in zip(cuts, cuts[1:]):
                if a != c:
                    edge(("t", a, li), ("t", c, li), math.hypot(c[0] - a[0], c[1] - a[1]) / 1e6, ("seg", t, (a, c)))
        # pads of this net
        for key, hp in [(k, q) for k, v in hpads.items() for q in v]:
            if nn(hp.GetNetname()) != net:
                continue
            pn = ("p",) + key
            adj.setdefault(pn, [])
            for li, nodes in nodes_by_layer.items():
                if not hp.IsOnLayer(ch[li]):
                    continue
                for q in nodes:
                    if hp.HitTest(pcbnew.VECTOR2I(q[0], q[1])):
                        edge(pn, ("t", q, li), 0.0, None)
        graphs[net] = adj
        return adj

    def shortest(adj, srcs, dsts):
        dist, prev, pq = {}, {}, []
        for s in srcs:
            if s in adj:
                dist[s] = 0.0
                heapq.heappush(pq, (0.0, s))
        dset = set(dsts)
        while pq:
            d, u = heapq.heappop(pq)
            if d > dist.get(u, 1e18):
                continue
            if u in dset:
                path = []
                while u in prev:
                    pu, pl = prev[u]
                    path.append(pl)
                    u = pu
                return d, path
            for v, w, pl in adj.get(u, ()):
                nd = d + w
                if nd < dist.get(v, 1e18):
                    dist[v] = nd
                    prev[v] = (u, pl)
                    heapq.heappush(pq, (nd, v))
        return None, None

    # ---- path per row
    plan = []
    for r in rows:
        ent = {"i": r["i"], "net": r["net"], "pieces": [], "len": 0.0, "vias": 0, "status": "ok"}
        sides = []
        for key in ("ua", "ub"):
            it = by_uuid.get(r.get(key)) if r.get(key) else None
            if it is None:
                sides = None
                break
            _, pads = island(conn, [it])
            sides.append({pad_key(p.GetParentFootprint(), p) for p in pads.values()})
        if not sides or not sides[0] or not sides[1]:
            ent["status"] = "NO-PATH"
            ent["why"] = "item missing" if sides is None else "island without pad"
            plan.append(ent)
            continue
        ent["sides"] = sides
        adj = graph(r["net"])
        d, path = shortest(adj, [("p",) + k for k in sides[0]], [("p",) + k for k in sides[1]])
        if d is None:
            ent["status"] = "NO-PATH"
            ent["why"] = "no human copper path"
        else:
            ent["len"] = d
            ent["path"] = [pl for pl in path if pl]
        plan.append(ent)
    # ---- overlay as data (the driver writes the text: SaveBoard rewrites nets of overlapping copper)
    import uuid as uuidlib

    def mm(v):
        return round(v / 1e6, 6)

    def lname(i):
        return pcbnew.BOARD.GetStandardLayerName(cr[i])

    added = {}  # piece key -> uuid
    adds = []
    for ent in plan:
        if ent["status"] != "ok":
            continue
        for kind, t, extra in ent.get("path", []):
            if kind == "via":
                key = ("via", pt(t.GetPosition()))
            elif kind == "arc":
                key = ("arc", lidx_h.get(t.GetLayer()), pt(t.GetStart()), pt(t.GetEnd()))
            else:
                key = ("seg", lidx_h.get(t.GetLayer()), extra)
            if key not in added:
                u = str(uuidlib.uuid4())
                added[key] = u
                d = {"uuid": u, "kind": kind, "net": ent["net"]}
                if kind == "via":
                    d.update({"at": [mm(t.GetPosition().x), mm(t.GetPosition().y)], "size": mm(t.GetWidth(t.TopLayer())),
                              "drill": mm(t.GetDrillValue()), "vtype": int(t.GetViaType()),
                              "layers": [lname(lidx_h[t.TopLayer()]), lname(lidx_h[t.BottomLayer()])]})
                elif kind == "arc":
                    d.update({"start": [mm(t.GetStart().x), mm(t.GetStart().y)], "mid": [mm(t.GetMid().x), mm(t.GetMid().y)],
                              "end": [mm(t.GetEnd().x), mm(t.GetEnd().y)], "width": mm(t.GetWidth()),
                              "layer": lname(lidx_h[t.GetLayer()])})
                else:
                    d.update({"start": [mm(extra[0][0]), mm(extra[0][1])], "end": [mm(extra[1][0]), mm(extra[1][1])],
                              "width": mm(t.GetWidth()), "layer": lname(lidx_h[t.GetLayer()])})
                adds.append(d)
                out["items"][u] = [("via" if kind == "via" else kind), ent["net"], "ADDED"]
            ent["pieces"].append(added[key])
            if kind == "via":
                ent["vias"] += 1
    out["adds"] = adds
    for ent in plan:
        row = {"i": ent["i"], "status": ent["status"], "why": ent.get("why", "")}
        if ent["status"] == "ok":
            row["added"] = sorted(set(ent["pieces"]))
            row["path_len"] = round(ent["len"], 3)
            row["path_vias"] = ent["vias"]
            row["sides"] = [sorted(list(k) for k in s) for s in ent["sides"]]
        out["rows"].append(row)
    json.dump(out, open(sys.argv[2], "w"))


def close_phase():
    """argv: job.json out.json close <plan.json>: reads job['overlay'] (text overlay written by the driver) and reports,
    per row, whether an island-1 pad now reaches an island-2 pad. BuildConnectivity may rewrite nets; nothing is saved."""
    plan = json.load(open(sys.argv[4]))
    B = pcbnew.LoadBoard(json.load(open(sys.argv[1]))["overlay"])
    B.BuildConnectivity()
    conn = B.GetConnectivity()
    allp = [p for fp in B.GetFootprints() for p in fp.Pads()]
    res = {}
    for row in plan["rows"]:
        if row["status"] != "ok":
            continue
        a = {tuple(k) for k in row["sides"][0]}
        b = {tuple(k) for k in row["sides"][1]}
        start = next((p for p in allp if pad_key(p.GetParentFootprint(), p) in a), None)
        if start is None:
            res[row["i"]] = False
            continue
        _, pads = island(conn, [start])
        reach = {pad_key(p.GetParentFootprint(), p) for p in pads.values()}
        res[row["i"]] = bool(reach & b)
    json.dump(res, open(sys.argv[2], "w"))


if __name__ == "__main__":
    if pcbnew.Version().split("+")[0] != "9.0.8":
        print("pcbnew version " + pcbnew.Version())
        sys.exit(2)
    if len(sys.argv) > 3 and sys.argv[3] == "close":
        close_phase()
    else:
        main()
