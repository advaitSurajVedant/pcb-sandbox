"""v17 (pcb-bi3): single-net grid A* with pcbnew. Run with KiCad's python (/usr/bin/python3: pcbnew + numpy), not uv.

    python3 gridroute.py <board.kicad_pcb> <out.kicad_pcb> <net> <uuidA> <uuidB> <min_w_mm> <clr_mm> <edge_mm> <budget_s>

Connects the component holding item B to the component holding item A (the two items of a DRC unconnected_items
violation) with tracks + through vias on a grid, treating every other-net copper item as an obstacle (pads, tracks,
vias; zones are left to the refill). Writes <out> and prints one JSON line {ok, segments, vias, ...}.
"""
import heapq
import json
import math
import os
import sys
import time

import numpy as np
import pcbnew

if pcbnew.Version().split("+")[0] != "9.0.8":  # same pin as eval/kicad_py.py
    print(json.dumps({"ok": False, "error": "pcbnew version " + pcbnew.Version()}))
    sys.exit(2)

MM = 1_000_000
PADCLR = False  # E193: a pad's own (local) clearance also widens its hole clearance; argument `grid-padclr`
GRIDX = set()  # pcb-mh3e: {'ARC', 'HOLE', 'MASK'} when argument 10 is `grid-rules` (set in main); never from the environment
VIA_COST = float(os.environ.get("GRID_VIA_COST", 25.0))   # in grid steps (E435: env override for the diagnosis arm only)


class _V:
    """pcbnew.VECTOR2I that accepts floats / numpy ints."""

    def __new__(cls, x, y):
        return pcbnew.VECTOR2I(int(x), int(y))


_DISKS: dict = {}


def _stamp(blk, cx, cy, r_cells):
    h, w = blk.shape
    r = int(math.ceil(r_cells))
    y0, y1, x0, x1 = max(0, cy - r), min(h, cy + r + 1), max(0, cx - r), min(w, cx + r + 1)
    if y0 >= y1 or x0 >= x1:
        return
    if os.environ.get("GRID_FAST"):   # E210: the disk of this radius is built once, then cut to the board
        dk = _DISKS.get(r_cells)
        if dk is None:
            g = np.arange(-r, r + 1)
            dk = _DISKS[r_cells] = (g[:, None] ** 2 + g[None, :] ** 2) <= r_cells ** 2
        blk[y0:y1, x0:x1] |= dk[y0 - (cy - r):y1 - (cy - r), x0 - (cx - r):x1 - (cx - r)]
        return
    yy, xx = np.ogrid[y0:y1, x0:x1]
    blk[y0:y1, x0:x1] |= ((yy - cy) ** 2 + (xx - cx) ** 2) <= r_cells ** 2


def _capsule(blk, x0, y0, x1, y1, ox, oy, pitch, reach):
    n = max(1, int(math.hypot(x1 - x0, y1 - y0) / (pitch * 0.5)))
    rc = reach / pitch
    for i in range(n + 1):
        t = i / n
        _stamp(blk, int(round((x0 + (x1 - x0) * t - ox) / pitch)), int(round((y0 + (y1 - y0) * t - oy) / pitch)), rc)


def _arc_chords(d, sag=0.01 * MM):
    """pcb-2cs8 ARC: chords of the arc start-mid-end with a sagitta of at most `sag` (at least 2 chords)."""
    a, m, b = d.GetStart(), d.GetArcMid(), d.GetEnd()
    ax, ay, mx, my, bx, by = a.x, a.y, m.x, m.y, b.x, b.y
    det = 2 * (ax * (my - by) + mx * (by - ay) + bx * (ay - my))
    if abs(det) < 1e-9:
        return [(a, m), (m, b)]
    ux = ((ax * ax + ay * ay) * (my - by) + (mx * mx + my * my) * (by - ay) + (bx * bx + by * by) * (ay - my)) / det
    uy = ((ax * ax + ay * ay) * (bx - mx) + (mx * mx + my * my) * (ax - bx) + (bx * bx + by * by) * (mx - ax)) / det
    r = math.hypot(ax - ux, ay - uy)
    a0, am, a1 = (math.atan2(y - uy, x - ux) for x, y in ((ax, ay), (mx, my), (bx, by)))
    two = 2 * math.pi
    ccw = (a1 - a0) % two
    sweep = ccw if (am - a0) % two < ccw else ccw - two
    step = 2 * math.acos(max(-1.0, 1 - sag / r)) if r > sag else math.pi / 2
    n = max(2, int(math.ceil(abs(sweep) / step)))
    ring = [_V(ux + r * math.cos(a0 + sweep * k / n), uy + r * math.sin(a0 + sweep * k / n)) for k in range(n + 1)]
    return list(zip(ring[:-1], ring[1:]))


FINE_MARGIN_MM = 12.0
FINE_CELLS = 1_500_000


def _search_fast(blk, vblk, start, goal, W, H, nl, gx0, gx1, gy0, gy1, t0, budget):
    """The same A* as in main() (same neighbour order, costs, heap keys, so the same path), on flat lists with a
    blocked 1-cell border; returns (found key, {node: parent} along the path, expanded) in main()'s key space."""
    Wp, Hp = W + 2, H + 2
    capp = Wp * Hp
    cap = W * H

    def pad(a, val):
        p = np.full((Hp, Wp), val, bool)
        p[1:-1, 1:-1] = a
        return p.ravel().tolist()

    bl = [pad(b, True) for b in blk]
    vb = pad(vblk, True)
    gl = [pad(g, False) for g in goal]
    best = [1e18] * (nl * capp)
    par = {}
    heap = []
    push, pop = heapq.heappush, heapq.heappop
    for i in range(nl):
        for y, x in zip(*np.nonzero(start[i])):
            x, y = int(x), int(y)
            k = i * capp + (y + 1) * Wp + x + 1
            best[k] = 0.0
            dx = max(gx0 - x, 0, x - gx1)
            dy = max(gy0 - y, 0, y - gy1)
            push(heap, (max(dx, dy) + 0.414 * min(dx, dy), 0.0, k))
    offs = [(1, 1.0), (-1, 1.0), (Wp, 1.0), (-Wp, 1.0), (Wp + 1, 1.414), (1 - Wp, 1.414), (Wp - 1, 1.414), (-Wp - 1, 1.414)]
    found, expanded = None, 0
    while heap:
        f, g, k = pop(heap)
        if g > best[k]:
            continue
        i, r = divmod(k, capp)
        if gl[i][r]:
            found = k
            break
        expanded += 1
        if expanded % 2000 == 0 and time.monotonic() - t0 > budget:
            break
        b = bl[i]
        base = i * capp
        y, x = divmod(r, Wp)
        x -= 1
        y -= 1
        for d, cost in offs:
            if b[r + d]:
                continue
            if cost > 1.0:   # diagonal: both orthogonal neighbours must be free (same test as the dx/dy one)
                if d == Wp + 1:
                    o1, o2 = 1, Wp
                elif d == 1 - Wp:
                    o1, o2 = 1, -Wp
                elif d == Wp - 1:
                    o1, o2 = -1, Wp
                else:
                    o1, o2 = -1, -Wp
                if b[r + o1] or b[r + o2]:
                    continue
            k2 = base + r + d
            g2 = g + cost
            if g2 < best[k2]:
                best[k2] = g2
                par[k2] = k
                r2 = r + d
                ny, nx = divmod(r2, Wp)
                nx -= 1
                ny -= 1
                dx = max(gx0 - nx, 0, nx - gx1)
                dy = max(gy0 - ny, 0, ny - gy1)
                push(heap, (g2 + (max(dx, dy) + 0.414 * min(dx, dy)), g2, k2))
        if not vb[r]:
            dx = max(gx0 - x, 0, x - gx1)
            dy = max(gy0 - y, 0, y - gy1)
            h = max(dx, dy) + 0.414 * min(dx, dy)
            for j in range(nl):
                if j != i and not bl[j][r]:
                    k2 = j * capp + r
                    g2 = g + VIA_COST
                    if g2 < best[k2]:
                        best[k2] = g2
                        par[k2] = k
                        push(heap, (g2 + h, g2, k2))

    def orig(k):
        i, r = divmod(k, capp)
        yy, xx = divmod(r, Wp)
        return i * cap + (yy - 1) * W + (xx - 1)

    if found is None:
        return None, {}, expanded
    parent, k = {}, found
    while k in par:
        parent[orig(k)] = orig(par[k])
        k = par[k]
    return orig(found), parent, expanded


def main():
    t0 = time.monotonic()
    src, dst, netname, ua, ub = sys.argv[1:6]
    min_w, clr, edge, budget = (float(v) for v in sys.argv[6:10])
    if "grid-rules" in sys.argv[10:]:
        GRIDX.update(("ARC", "HOLE", "MASK"))
    global PADCLR
    PADCLR = "grid-padclr" in sys.argv[10:]
    legal = "grid-legal" in sys.argv[10:]  # v30 (pcb-8ynd): mask graphics, via clearance at start cells, PCB_TARGET
    net_width = "grid-net-width" in sys.argv[10:]  # v24 (pcb-rk3p): the net's own class width, resolved by name
    w, c, e = int(min_w * MM), int(clr * MM), int(edge * MM)
    c_in = c
    board = pcbnew.LoadBoard(src)
    _ph = {"load": round(time.monotonic() - t0, 2)}
    ds = board.GetDesignSettings()
    try:  # the DRC clearance is the netclass one, often larger than the board minimum
        ns = ds.m_NetSettings
        cl = [ns.GetDefaultNetclass().GetClearance() or 0] + [(n.GetClearance() or 0) for n in ns.GetNetclasses().values()]
        c = max([c, int(ds.m_MinClearance)] + [int(x) for x in cl])
    except Exception:  # noqa: BLE001 - API differences: keep the argument
        pass
    via_d = max(int(ds.m_ViasMinSize), int(0.6 * MM))
    via_dr = max(int(ds.m_MinThroughDrill), int(0.3 * MM))
    # design width of the net: its netclass, else the Default netclass, never below max(board minimum, 0.1 mm)
    nclass, dclass = None, None
    try:
        nclass = board.FindNet(netname).GetNetClass()
        dclass = ds.m_NetSettings.GetDefaultNetclass()
    except Exception:  # noqa: BLE001 - API differences
        pass

    def _nc(getter, floor):
        v = 0
        for k in (nclass, dclass):
            try:
                v = int(getattr(k, getter)() or 0)
            except Exception:  # noqa: BLE001
                v = 0
            if v > 0:
                break
        return max(v, floor)

    w = _nc("GetTrackWidth", max(w, int(0.1 * MM)))
    if net_width:  # GetNetClass() is an opaque object in KiCad 9 (Default would be taken): resolve the class by name
        try:
            w = max(w, int(ds.m_NetSettings.GetEffectiveNetClass(netname).GetTrackWidth() or 0))
        except Exception:  # noqa: BLE001 - API differences: keep the Default-class width
            pass
    via_d = _nc("GetViaDiameter", via_d)
    via_dr = min(_nc("GetViaDrill", via_dr), via_d - int(0.2 * MM))
    layers = [l for l in board.GetEnabledLayers().CuStack()]
    nl = len(layers)
    bb = board.GetBoardEdgesBoundingBox()
    pitch = int(0.1 * MM)
    if "grid-fine" in sys.argv[10:]:  # v36 (pcb-nbpp): 0.05 mm pitch inside a window around the two items
        items0 = {}
        for it in list(board.GetTracks()) + list(board.GetPads()):
            items0[it.m_Uuid.AsString()] = it
        if ua not in items0 or ub not in items0:
            print(json.dumps({"ok": False, "error": "items not found"}))
            return
        pa, pb = items0[ua].GetPosition(), items0[ub].GetPosition()
        mg = int(FINE_MARGIN_MM * MM)
        x0, x1 = max(bb.GetX(), min(pa.x, pb.x) - mg), min(bb.GetRight(), max(pa.x, pb.x) + mg)
        y0, y1 = max(bb.GetY(), min(pa.y, pb.y) - mg), min(bb.GetBottom(), max(pa.y, pb.y) + mg)
        pitch = int(0.05 * MM)
        if ((x1 - x0) // pitch + 1) * ((y1 - y0) // pitch + 1) > FINE_CELLS:
            print(json.dumps({"ok": False, "error": "window too big"}))
            return
        bb = pcbnew.BOX2I(_V(x0, y0), _V(x1 - x0, y1 - y0))
    while ((bb.GetWidth() // pitch) + 1) * ((bb.GetHeight() // pitch) + 1) > 1_500_000:
        pitch = int(pitch * 1.25)
    ox, oy = bb.GetX(), bb.GetY()
    W, H = bb.GetWidth() // pitch + 1, bb.GetHeight() // pitch + 1
    netcode = None
    for n in board.GetNetInfo().NetsByName().values():
        if n.GetNetname() == netname:
            netcode = n.GetNetCode()
    if netcode is None:
        print(json.dumps({"ok": False, "error": "net not found"}))
        return
    slack = (0.75 if "grid-slack" in sys.argv[10:] else 0.35) * pitch   # E193: a diagonal can cut a corner by up to 0.71 pitch
    blk = [np.zeros((H, W), bool) for _ in layers]       # track centre not allowed
    vblk = np.zeros((H, W), bool)                       # via centre not allowed (any layer)
    goal = [np.zeros((H, W), bool) for _ in layers]
    start = [np.zeros((H, W), bool) for _ in layers]
    lidx = {l: i for i, l in enumerate(layers)}

    def cell(p):
        return int(round((p.x - ox) / pitch)), int(round((p.y - oy) / pitch))

    items = {}
    for it in list(board.GetTracks()) + list(board.GetPads()):
        items[it.m_Uuid.AsString()] = it
    A, B = items.get(ua), items.get(ub)
    if A is None or B is None:
        print(json.dumps({"ok": False, "error": "items not found"}))
        return
    conn = board.GetConnectivity()

    def comp(it):
        try:
            got = [it] + list(conn.GetConnectedItems(it, [pcbnew.PCB_TRACE_T, pcbnew.PCB_VIA_T, pcbnew.PCB_PAD_T]))
        except Exception:
            got = [it]
        return {x.m_Uuid.AsString(): x for x in got}

    ca, cb = comp(A), comp(B)
    _ph["pre_obst"] = round(time.monotonic() - t0, 2)
    # obstacles
    for it in items.values():
        if it.GetNetCode() == netcode:
            continue
        if isinstance(it, pcbnew.PCB_TRACK):
            if it.Type() == pcbnew.PCB_VIA_T:
                wd = it.GetWidth(layers[0]) if hasattr(it, "GetWidth") else via_d
                for i in range(nl):
                    _stamp(blk[i], *cell(it.GetPosition()), (wd / 2 + c + w / 2 + slack) / pitch)
                _stamp(vblk, *cell(it.GetPosition()), (wd / 2 + c + via_d / 2 + slack) / pitch)
            else:
                i = lidx.get(it.GetLayer())
                if i is None:
                    continue
                s, en = it.GetStart(), it.GetEnd()
                _capsule(blk[i], s.x, s.y, en.x, en.y, ox, oy, pitch, it.GetWidth() / 2 + c + w / 2 + slack)
                _capsule(vblk, s.x, s.y, en.x, en.y, ox, oy, pitch, it.GetWidth() / 2 + c + via_d / 2 + slack)
        else:  # pad
            bx = it.GetBoundingBox()
            if os.environ.get("GRID_FAST"):   # E210: one HitTest sweep per pad and clearance, applied to every layer it is on
                ls = it.GetLayerSet()
                on = [i for i, l in enumerate(layers) if ls.Contains(l)]
                if not on:
                    continue
                for extra, tgt in ((w / 2, [blk[i] for i in on]), (via_d / 2, [vblk])):
                    acc = int(c + extra + slack)
                    cx0, cy0 = (bx.GetX() - acc - ox) // pitch, (bx.GetY() - acc - oy) // pitch
                    cx1, cy1 = (bx.GetRight() + acc - ox) // pitch + 1, (bx.GetBottom() + acc - oy) // pitch + 1
                    ya, yb, xa, xb = max(0, cy0), min(H, cy1 + 1), max(0, cx0), min(W, cx1 + 1)
                    for yy in range(ya, yb):
                        for xx in range(xa, xb):
                            if not all(a[yy, xx] for a in tgt) and it.HitTest(_V(ox + xx * pitch, oy + yy * pitch), acc):
                                for a in tgt:
                                    a[yy, xx] = True
                continue
            for i, l in enumerate(layers):
                if not it.GetLayerSet().Contains(l):
                    continue
                for arr, extra in ((blk[i], w / 2), (vblk, via_d / 2)):
                    acc = int(c + extra + slack)
                    cx0, cy0 = (bx.GetX() - acc - ox) // pitch, (bx.GetY() - acc - oy) // pitch
                    cx1, cy1 = (bx.GetRight() + acc - ox) // pitch + 1, (bx.GetBottom() + acc - oy) // pitch + 1
                    for yy in range(max(0, cy0), min(H, cy1 + 1)):
                        for xx in range(max(0, cx0), min(W, cx1 + 1)):
                            if not arr[yy, xx] and it.HitTest(_V(ox + xx * pitch, oy + yy * pitch), acc):
                                arr[yy, xx] = True
    if "HOLE" in GRIDX or "MASK" in GRIDX:  # pcb-2cs8: drilled-hole and mask-opening rules
        hclr, h2h = int(ds.m_HoleClearance), int(ds.m_HoleToHoleMin)
        pm = int(ds.m_SolderMaskExpansion)
        holes = []   # (x, y, radius, netcode)
        for pd in board.GetPads():
            dz = pd.GetDrillSize()
            if max(dz.x, dz.y) > 0:
                holes.append((pd.GetPosition().x, pd.GetPosition().y, max(dz.x, dz.y) / 2, pd.GetNetCode(),
                              max(hclr, pd.GetLocalClearance() or 0) if PADCLR else hclr))
        for tr in board.GetTracks():
            if tr.Type() == pcbnew.PCB_VIA_T:
                holes.append((tr.GetPosition().x, tr.GetPosition().y, tr.GetDrillValue() / 2, tr.GetNetCode(), hclr))
        if "HOLE" in GRIDX:
            for hx, hy, hr, hn, hcl in holes:
                cx_, cy_ = cell(_V(hx, hy))
                if hn != netcode:   # track of another net: edge to hole wall >= hole clearance
                    for i in range(nl):
                        _stamp(blk[i], cx_, cy_, (hr + hcl + w / 2 + slack) / pitch)
                    # a new via's drill wall to the other net's copper is covered by via_d/2 + c below; its hole wall:
                    _stamp(vblk, cx_, cy_, (hr + hcl + via_dr / 2 + slack) / pitch)
                _stamp(vblk, cx_, cy_, (hr + h2h + via_dr / 2 + slack) / pitch)   # hole to hole, same net too
            for it in items.values():   # new via drill vs other-net copper: wall to copper >= hole clearance
                if it.GetNetCode() == netcode:
                    continue
                if isinstance(it, pcbnew.PCB_TRACK) and it.Type() != pcbnew.PCB_VIA_T:
                    # pcb-no12: on a routed layer the copper rule above (c + via_d/2) already holds this capsule when
                    # c + via_d/2 >= hclr + via_dr/2; stamping it again only costs deadline time (pwm-2420-lus: +5 s per call)
                    if c + via_d / 2 >= hclr + via_dr / 2 and it.GetLayer() in lidx:
                        continue
                    s, en = it.GetStart(), it.GetEnd()
                    _capsule(vblk, s.x, s.y, en.x, en.y, ox, oy, pitch, it.GetWidth() / 2 + hclr + via_dr / 2 + slack)
                elif not isinstance(it, pcbnew.PCB_TRACK):
                    bx = it.GetBoundingBox()
                    acc = int(hclr + via_dr / 2 + slack)
                    cx0, cy0 = (bx.GetX() - acc - ox) // pitch, (bx.GetY() - acc - oy) // pitch
                    cx1, cy1 = (bx.GetRight() + acc - ox) // pitch + 1, (bx.GetBottom() + acc - oy) // pitch + 1
                    for yy in range(max(0, cy0), min(H, cy1 + 1)):
                        for xx in range(max(0, cx0), min(W, cx1 + 1)):
                            if not vblk[yy, xx] and it.HitTest(_V(ox + xx * pitch, oy + yy * pitch), acc):
                                vblk[yy, xx] = True
        if "MASK" in GRIDX:
            mfront, mback = pcbnew.F_Mask, pcbnew.B_Mask
            for it in items.values():
                if it.GetNetCode() == netcode:
                    continue
                if isinstance(it, pcbnew.PCB_TRACK):
                    if it.Type() != pcbnew.PCB_VIA_T:
                        continue
                    wd = it.GetWidth(layers[0])
                    ok_l = []
                    for i, l in enumerate(layers):
                        ml = mfront if l == pcbnew.F_Cu else (mback if l == pcbnew.B_Cu else None)
                        try:
                            if ml is not None and not it.IsTented(ml):
                                ok_l.append(i)
                        except Exception:  # noqa: BLE001
                            pass
                    mg = pm + int(0.01 * MM)
                    if mg > c and ok_l:
                        for i in ok_l:
                            _stamp(blk[i], *cell(it.GetPosition()), (wd / 2 + mg + w / 2 + slack) / pitch)
                        _stamp(vblk, *cell(it.GetPosition()), (wd / 2 + mg + via_d / 2 + slack) / pitch)
                    continue
                for i, l in enumerate(layers):
                    ml = mfront if l == pcbnew.F_Cu else (mback if l == pcbnew.B_Cu else None)
                    if ml is None or not it.GetLayerSet().Contains(ml) or not it.GetLayerSet().Contains(l):
                        continue
                    mg = int(it.GetSolderMaskExpansion(l)) + int(0.01 * MM)
                    if mg <= c:
                        continue
                    bx = it.GetBoundingBox()
                    for arr, extra in ((blk[i], w / 2), (vblk, via_d / 2)):
                        acc = int(mg + extra + slack)
                        cx0, cy0 = (bx.GetX() - acc - ox) // pitch, (bx.GetY() - acc - oy) // pitch
                        cx1, cy1 = (bx.GetRight() + acc - ox) // pitch + 1, (bx.GetBottom() + acc - oy) // pitch + 1
                        for yy in range(max(0, cy0), min(H, cy1 + 1)):
                            for xx in range(max(0, cx0), min(W, cx1 + 1)):
                                if not arr[yy, xx] and it.HitTest(_V(ox + xx * pitch, oy + yy * pitch), acc):
                                    arr[yy, xx] = True
    _ph["post_pads_tracks"] = round(time.monotonic() - t0, 2)
    # edge keepout
    for d in board.GetDrawings():
        if d.GetLayer() != pcbnew.Edge_Cuts:
            continue
        if legal and d.GetClass() == "PCB_TARGET":  # no GetStart: a crash before v30 (kitspace_flypi)
            continue
        pts = []
        sh = d.GetShape()
        if sh == pcbnew.SHAPE_T_SEGMENT:
            pts = [(d.GetStart(), d.GetEnd())]
        elif sh == pcbnew.SHAPE_T_RECT:
            a, b2 = d.GetStart(), d.GetEnd()
            q = [(a.x, a.y), (b2.x, a.y), (b2.x, b2.y), (a.x, b2.y), (a.x, a.y)]
            pts = [(_V(*q[k]), _V(*q[k + 1])) for k in range(4)]
        elif sh == pcbnew.SHAPE_T_ARC:
            if "ARC" in GRIDX:
                pts = _arc_chords(d)
            else:
                pts = [(d.GetStart(), d.GetArcMid()), (d.GetArcMid(), d.GetEnd())]
        elif sh == pcbnew.SHAPE_T_CIRCLE:
            r0 = d.GetRadius()
            ctr = d.GetCenter()
            ring = [_V(int(ctr.x + r0 * math.cos(k * math.pi / 18)), int(ctr.y + r0 * math.sin(k * math.pi / 18)))
                    for k in range(37)]
            pts = list(zip(ring[:-1], ring[1:]))
        for s, en in pts:
            for arr, extra in ((None, w / 2), (vblk, via_d / 2)):
                reach = e + extra + slack
                for i in range(nl) if arr is None else [None]:
                    _capsule(blk[i] if arr is None else arr, s.x, s.y, en.x, en.y, ox, oy, pitch, reach)
    if legal:  # v30: graphics and text on the mask layers are mask openings next to copper: keep clear (DRC solder_mask_bridge)
        mg = max(c, int(ds.m_SolderMaskExpansion) + int(0.05 * MM))
        gfx = list(board.GetDrawings())
        for fp in board.GetFootprints():
            gfx += list(fp.GraphicalItems())
        for d in gfx:
            for i, l in enumerate(layers):
                ml = pcbnew.F_Mask if l == pcbnew.F_Cu else (pcbnew.B_Mask if l == pcbnew.B_Cu else None)
                if ml is None or d.GetLayer() != ml or d.GetClass() == "PCB_TARGET":
                    continue
                for arr, extra in ((blk[i], w / 2), (vblk, via_d / 2)):
                    reach = mg + extra + slack
                    if d.GetClass() in ("PCB_SHAPE", "FP_SHAPE") and d.GetShape() == pcbnew.SHAPE_T_SEGMENT:
                        s0, e0 = d.GetStart(), d.GetEnd()
                        _capsule(arr, s0.x, s0.y, e0.x, e0.y, ox, oy, pitch, d.GetWidth() / 2 + reach)
                    else:
                        bx = d.GetBoundingBox()
                        cx0, cy0 = int((bx.GetX() - reach - ox) // pitch), int((bx.GetY() - reach - oy) // pitch)
                        cx1, cy1 = int((bx.GetRight() + reach - ox) // pitch) + 1, int((bx.GetBottom() + reach - oy) // pitch) + 1
                        arr[max(0, cy0):min(H, cy1 + 1), max(0, cx0):min(W, cx1 + 1)] = True
    _ph["post_edge_fp"] = round(time.monotonic() - t0, 2)
    # start / goal
    def paint(target, comp_items):
        for it in comp_items.values():
            if it.Type() == pcbnew.PCB_VIA_T:
                for i in range(nl):
                    _stamp(target[i], *cell(it.GetPosition()), 0.6)
            elif isinstance(it, pcbnew.PCB_TRACK):
                i = lidx.get(it.GetLayer())
                if i is not None:
                    s, en = it.GetStart(), it.GetEnd()
                    _capsule(target[i], s.x, s.y, en.x, en.y, ox, oy, pitch, 0.5 * pitch)
            else:
                for i, l in enumerate(layers):
                    if it.GetLayerSet().Contains(l):
                        _stamp(target[i], *cell(it.GetPosition()), 0.6)
    paint(start, cb)
    paint(goal, ca)
    if "grid-slack" in sys.argv[10:]:   # E193: a start/goal cell inside another net's clearance would end the path too close
        g2 = [goal[i] & ~blk[i] for i in range(nl)]
        s2 = [start[i] & ~blk[i] for i in range(nl)]
        if any(g.any() for g in g2) and any(x.any() for x in s2):
            goal, start = g2, s2
    for i in range(nl):  # a start/goal cell is always usable
        blk[i][start[i] | goal[i]] = False
    if not legal:  # v30: with grid-legal a via at a start cell still keeps the other nets' clearance
        vblk[np.any(start, axis=0)] = False
    _ph["pre_astar"] = round(time.monotonic() - t0, 2)
    # A*
    cap = W * H
    blk_l = [b.ravel().tolist() for b in blk]
    vb = vblk.ravel().tolist()
    gl = [g.ravel() for g in goal]
    gys, gxs = np.nonzero(np.any(goal, axis=0))
    if len(gys) == 0 or not any(s.any() for s in start):
        print(json.dumps({"ok": False, "error": "no start or goal"}))
        return
    gx0, gx1, gy0, gy1 = gxs.min(), gxs.max(), gys.min(), gys.max()

    def hfun(x, y):
        dx = max(gx0 - x, 0, x - gx1)
        dy = max(gy0 - y, 0, y - gy1)
        return max(dx, dy) + 0.414 * min(dx, dy)

    if os.environ.get("GRID_FAST"):   # E210: same search, flat lists + a blocked border (no bounds checks, no dict)
        found, parent, expanded = _search_fast(blk, vblk, start, goal, W, H, nl, int(gx0), int(gx1), int(gy0), int(gy1),
                                               t0, budget)
        heap = []
    else:
        best = {}
        parent = {}
        heap = []
        for i in range(nl):
            for y, x in zip(*np.nonzero(start[i])):
                k = i * cap + y * W + x
                best[k] = 0.0
                heapq.heappush(heap, (hfun(x, y), 0.0, k))
        found, expanded = None, 0
    nbr = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)]
    while heap:
        f, g, k = heapq.heappop(heap)
        if g > best.get(k, 1e18):
            continue
        i, r = divmod(k, cap)
        y, x = divmod(r, W)
        if gl[i][r]:
            found = k
            break
        expanded += 1
        if expanded % 2000 == 0 and time.monotonic() - t0 > budget:
            break
        for dx, dy, cost in nbr:
            nx, ny = x + dx, y + dy
            if 0 <= nx < W and 0 <= ny < H and not blk_l[i][ny * W + nx]:
                if dx and dy and (blk_l[i][y * W + nx] or blk_l[i][ny * W + x]):
                    continue
                k2 = i * cap + ny * W + nx
                g2 = g + cost
                if g2 < best.get(k2, 1e18):
                    best[k2] = g2
                    parent[k2] = k
                    heapq.heappush(heap, (g2 + hfun(nx, ny), g2, k2))
        if not vb[r]:
            for j in range(nl):
                if j != i and not blk_l[j][r]:
                    k2 = j * cap + r
                    g2 = g + VIA_COST
                    if g2 < best.get(k2, 1e18):
                        best[k2] = g2
                        parent[k2] = k
                        heapq.heappush(heap, (g2 + hfun(x, y), g2, k2))
    _ph["post_astar"] = round(time.monotonic() - t0, 2)
    if os.environ.get("GRID_TIMING"):
        print(json.dumps(_ph), file=sys.stderr)
    if found is None:
        print(json.dumps({"ok": False, "error": "no path", "expanded": expanded, "grid": [W, H, pitch / MM],
                          "capped": time.monotonic() - t0 > budget, "elapsed": round(time.monotonic() - t0, 1), "via_cost": VIA_COST, "layers": nl}))
        return
    path = [found]
    while path[-1] in parent:
        path.append(parent[path[-1]])
    path.reverse()
    pts = []
    for k in path:
        i, r = divmod(k, cap)
        y, x = divmod(r, W)
        pts.append((i, ox + x * pitch, oy + y * pitch))
    net = board.FindNet(netname)
    segs, vias = [], []
    run = [pts[0]]
    for p in pts[1:]:
        if p[0] != run[-1][0]:
            vias.append((p[1], p[2]))
            if len(run) > 0:
                segs.append(run)
            run = [p]
        else:
            run.append(p)
    segs.append(run)
    nseg = 0
    for r_ in segs:
        # drop collinear middle points
        keep = [r_[0]]
        for a, b2, c2 in zip(r_, r_[1:], r_[2:]):
            if (b2[1] - a[1]) * (c2[2] - b2[2]) != (b2[2] - a[2]) * (c2[1] - b2[1]):
                keep.append(b2)
        keep.append(r_[-1])
        for a, b2 in zip(keep, keep[1:]):
            if a[1:] == b2[1:]:
                continue
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(_V(a[1], a[2]))
            t.SetEnd(_V(b2[1], b2[2]))
            t.SetWidth(w)
            t.SetLayer(layers[a[0]])
            t.SetNet(net)
            board.Add(t)
            nseg += 1
    for vx, vy in vias:
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(_V(vx, vy))
        v.SetWidth(via_d)
        v.SetDrill(via_dr)
        v.SetViaType(pcbnew.VIATYPE_THROUGH)
        v.SetLayerPair(layers[0], layers[-1])
        v.SetNet(net)
        board.Add(v)
    pcbnew.SaveBoard(dst, board)
    print(json.dumps({"ok": True, "w_mm": w / MM, "segments": nseg, "vias": len(vias), "clr_mm": c / MM, "expanded": expanded, "grid": [W, H, pitch / MM],
                      "s": round(time.monotonic() - t0, 1)}))


if os.environ.get("GRID_PROF"):   # E210: top functions by own time to stderr
    import cProfile
    import pstats
    _pr = cProfile.Profile()
    _pr.runcall(main)
    pstats.Stats(_pr, stream=sys.stderr).sort_stats("tottime").print_stats(6)
else:
    main()
