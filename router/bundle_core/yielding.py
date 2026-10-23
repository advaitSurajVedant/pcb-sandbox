"""Core step 12 (option B): core nets whose copper crosses an open connection's straight path yield.

After the hand-off, each open connection (two pad positions from the DRC report) is a straight segment. A core
net whose lane (any layer) or via comes within `reach` mm of that segment blocks it; its copper is removed from
the finished board and the champion's pipeline runs once more in the time left, so the open nets and the yielded
nets are routed together. The caller keeps the result only if its score is strictly better."""
import math

REACH = 0.6        # mm: lane centre line to the open connection's straight path
MAX_SHARE = 0.10   # of the core's made connections that may yield
MIN_LEFT_S = 90.0  # time left after the hand-off below which no yield pass starts


def _seg_dist(p, q, a, b):
    """Smallest distance between segments pq and ab (mm)."""
    def pt(px, py, ax, ay, bx, by):
        dx, dy = bx - ax, by - ay
        L = dx * dx + dy * dy
        t = 0.0 if L == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L))
        return math.hypot(px - ax - t * dx, py - ay - t * dy)

    def cross(o, u, v):
        return (u[0] - o[0]) * (v[1] - o[1]) - (u[1] - o[1]) * (v[0] - o[0])

    d1, d2 = cross(p, q, a), cross(p, q, b)
    d3, d4 = cross(a, b, p), cross(a, b, q)
    if ((d1 > 0 > d2) or (d1 < 0 < d2)) and ((d3 > 0 > d4) or (d3 < 0 < d4)):
        return 0.0
    return min(pt(p[0], p[1], a[0], a[1], b[0], b[1]), pt(q[0], q[1], a[0], a[1], b[0], b[1]),
               pt(a[0], a[1], p[0], p[1], q[0], q[1]), pt(b[0], b[1], p[0], p[1], q[0], q[1]))


def blocking_nets(opens, lanes, vias, reach=REACH):
    """opens: [((x, y), (x, y))]; lanes: [{"net","poly",...}]; vias: [(x, y, net)]. Returns {net: crossings}."""
    hit = {}
    for p, q in opens:
        for ln in lanes:
            poly = ln["poly"]
            if any(_seg_dist(p, q, a, b) <= reach + ln.get("width", 0) / 2 for a, b in zip(poly, poly[1:])):
                hit[ln["net"]] = hit.get(ln["net"], 0) + 1
        for x, y, net in vias:
            if _seg_dist(p, q, (x, y), (x, y)) <= reach:
                hit[net] = hit.get(net, 0) + 1
    return hit


def pick(hit, lanes, made, max_share=MAX_SHARE):
    """Nets to yield, most-crossed first, while their lane count stays within max_share of the made connections."""
    per = {}
    for ln in lanes:
        per[ln["net"]] = per.get(ln["net"], 0) + 1
    cap = max(1, int(max_share * made))
    out, used = [], 0
    for net, _ in sorted(hit.items(), key=lambda kv: -kv[1]):
        if used + per.get(net, 1) <= cap:
            out.append(net)
            used += per.get(net, 1)
    return out


def open_pairs(report):
    """Straight paths of the DRC report's unconnected items: [((x, y), (x, y))]."""
    out = []
    for u in report.get("unconnected_items") or []:
        it = u.get("items") or []
        if len(it) >= 2:
            a, b = it[0]["pos"], it[1]["pos"]
            out.append(((a["x"], a["y"]), (b["x"], b["y"])))
    return out


def strip_nets(src, dst, nets):
    """Copy of the board without any track or via of the named nets (needs pcbnew)."""
    import pcbnew
    b = pcbnew.LoadBoard(str(src))
    names = set(nets)
    n = 0
    for t in list(b.GetTracks()):
        if t.GetNetname() in names:
            b.Remove(t)
            n += 1
    b.Save(str(dst))
    return n
