"""E095 (router/fr_keepout/powerfirst.py): power nets named by the name rule below (smallest first).
E095 step 1: lay power nets first with our own grid router (one process, many connections), trunk widths = netclass.

    /usr/bin/python3 scripts/e095_power.py <input.kicad_pcb> <out.kicad_pcb> <budget_s> [pitch_mm]
Per net: Prim-like growth over pads; each new pad is joined to the net's tree by A* (4-neighbour + through via).
Obstacles: every other-net pad/track/via + earlier power copper, clearance = max(netclass, min), board edge.
Prints one JSON line.
"""
import heapq, json, re, sys, time
import numpy as np
import pcbnew

MM = 1_000_000
src, dst, budget = sys.argv[1], sys.argv[2], float(sys.argv[3])
pitch_mm = float(sys.argv[4]) if len(sys.argv) > 4 else 0.2
t0 = time.monotonic()
board = pcbnew.LoadBoard(src)
ds = board.GetDesignSettings()
ns = ds.m_NetSettings
layers = [l for l in board.GetEnabledLayers().CuStack()]
nl = len(layers)
bb = board.GetBoardEdgesBoundingBox()
pitch = int(pitch_mm * MM)
ox, oy = bb.GetX(), bb.GetY()
W, H = bb.GetWidth() // pitch + 1, bb.GetHeight() // pitch + 1
N = W * H
edge = int(0.3 * MM)
V = lambda x, y: pcbnew.VECTOR2I(int(x), int(y))
nets = {n.GetNetname(): n for n in board.GetNetInfo().NetsByName().values()}

_PW = re.compile(r"^([+-]?\d+(\.\d+)?V\d*|[AD]?(GND|VCC|VDD|VSS|VEE))$", re.I)
_cnt = {}
for _p in board.GetPads():
    _cnt[_p.GetNetname()] = _cnt.get(_p.GetNetname(), 0) + 1
POWER = sorted((n for n in nets if n and _PW.match(n.split("/")[-1]) and _cnt.get(n, 0) >= 2), key=lambda n: _cnt[n])


def cell(x, y):
    return int(round((x - ox) / pitch)), int(round((y - oy) / pitch))


def rect(arr, x0, y0, x1, y1):
    cx0, cy0 = max(0, int((x0 - ox) // pitch)), max(0, int((y0 - oy) // pitch))
    cx1, cy1 = min(W, int((x1 - ox) // pitch) + 2), min(H, int((y1 - oy) // pitch) + 2)
    if cx0 < cx1 and cy0 < cy1:
        arr[cy0:cy1, cx0:cx1] = True


def capsule(arr, ax, ay, bx, by, r):
    x0, x1 = min(ax, bx) - r, max(ax, bx) + r
    y0, y1 = min(ay, by) - r, max(ay, by) + r
    cx0, cy0 = max(0, int((x0 - ox) // pitch)), max(0, int((y0 - oy) // pitch))
    cx1, cy1 = min(W, int((x1 - ox) // pitch) + 2), min(H, int((y1 - oy) // pitch) + 2)
    if cx0 >= cx1 or cy0 >= cy1:
        return
    xs = ox + np.arange(cx0, cx1) * pitch
    ys = oy + np.arange(cy0, cy1) * pitch
    X, Y = np.meshgrid(xs, ys)
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    t = np.zeros_like(X, dtype=float) if L2 == 0 else np.clip(((X - ax) * dx + (Y - ay) * dy) / L2, 0, 1)
    d2 = (X - (ax + t * dx)) ** 2 + (Y - (ay + t * dy)) ** 2
    arr[cy0:cy1, cx0:cx1] |= d2 <= float(r) ** 2


# static geometry
pads = list(board.GetPads())
edge_segs = []
for d in board.GetDrawings():
    if d.GetLayer() != pcbnew.Edge_Cuts:
        continue
    if d.GetClass() == "PCB_TARGET":
        continue
    sh = d.GetShape()
    if sh == pcbnew.SHAPE_T_SEGMENT:
        edge_segs.append((d.GetStart(), d.GetEnd()))
    elif sh == pcbnew.SHAPE_T_RECT:
        a, b = d.GetStart(), d.GetEnd()
        q = [(a.x, a.y), (b.x, a.y), (b.x, b.y), (a.x, b.y), (a.x, a.y)]
        edge_segs += [(V(*q[k]), V(*q[k + 1])) for k in range(4)]
    elif sh in (pcbnew.SHAPE_T_ARC,):
        edge_segs += [(d.GetStart(), d.GetArcMid()), (d.GetArcMid(), d.GetEnd())]
laid = []   # (li, ax, ay, bx, by, w)
laid_vias = []   # (x, y, dia)
ins = [t for t in board.GetTracks()]


def build(netname, w, c, via_d):
    blk = [np.zeros((H, W), bool) for _ in range(nl)]
    vblk = np.zeros((H, W), bool)
    for p in pads:
        if p.GetNetname() == netname:
            continue
        bx = p.GetBoundingBox()
        for i, l in enumerate(layers):
            if p.GetLayerSet().Contains(l):
                a = c + w // 2
                rect(blk[i], bx.GetX() - a, bx.GetY() - a, bx.GetRight() + a, bx.GetBottom() + a)
        a = c + via_d // 2
        if any(p.GetLayerSet().Contains(l) for l in layers):
            rect(vblk, bx.GetX() - a, bx.GetY() - a, bx.GetRight() + a, bx.GetBottom() + a)
    for t in ins:
        if t.GetNetname() == netname:
            continue
        if t.Type() == pcbnew.PCB_VIA_T:
            for i in range(nl):
                capsule(blk[i], t.GetPosition().x, t.GetPosition().y, t.GetPosition().x, t.GetPosition().y, t.GetWidth(layers[0]) // 2 + c + w // 2)
            capsule(vblk, t.GetPosition().x, t.GetPosition().y, t.GetPosition().x, t.GetPosition().y, t.GetWidth(layers[0]) // 2 + c + via_d // 2)
        else:
            i = layers.index(t.GetLayer()) if t.GetLayer() in layers else None
            if i is None:
                continue
            s, e = t.GetStart(), t.GetEnd()
            capsule(blk[i], s.x, s.y, e.x, e.y, t.GetWidth() // 2 + c + w // 2)
            capsule(vblk, s.x, s.y, e.x, e.y, t.GetWidth() // 2 + c + via_d // 2)
    for li, ax, ay, bx, by, ww, nn in laid:
        if nn == netname:
            continue
        capsule(blk[li], ax, ay, bx, by, ww // 2 + c + w // 2)
        capsule(vblk, ax, ay, bx, by, ww // 2 + c + via_d // 2)
    for x, y, dd, nn in laid_vias:
        if nn == netname:
            continue
        for i in range(nl):
            capsule(blk[i], x, y, x, y, dd // 2 + c + w // 2)
        capsule(vblk, x, y, x, y, dd // 2 + c + via_d // 2)
    for s, e in edge_segs:
        for i in range(nl):
            capsule(blk[i], s.x, s.y, e.x, e.y, edge + w // 2)
        capsule(vblk, s.x, s.y, e.x, e.y, edge + via_d // 2)
    return blk, vblk


def astar(blk, vblk, srcs, tree, anchor, via_cost, cap):
    """srcs: list of (li, cx, cy). tree: list of bytearray(N) per layer (1 = goal). Returns list of (li,cx,cy) or None."""
    flat = [b.ravel() for b in blk]
    vf = vblk.ravel()
    ax, ay = anchor
    dist = {}
    parent = {}
    heap = []
    for li, cx, cy in srcs:
        s = li * N + cy * W + cx
        dist[s] = 0.0
        heapq.heappush(heap, (0.8 * (abs(cx - ax) + abs(cy - ay)), 0.0, s))
    n = 0
    while heap:
        f, g, s = heapq.heappop(heap)
        if g > dist.get(s, 1e18):
            continue
        li, r = divmod(s, N)
        cy, cx = divmod(r, W)
        if tree[li][r]:
            path = [s]
            while path[-1] in parent:
                path.append(parent[path[-1]])
            return [(q // N, (q % N) % W, (q % N) // W) for q in path]
        n += 1
        if n > cap:
            return None
        fl = flat[li]
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            x2, y2 = cx + dx, cy + dy
            if x2 < 0 or y2 < 0 or x2 >= W or y2 >= H:
                continue
            r2 = y2 * W + x2
            if fl[r2] and not tree[li][r2]:
                continue
            s2 = li * N + r2
            g2 = g + 1.0
            if g2 < dist.get(s2, 1e18):
                dist[s2] = g2
                parent[s2] = s
                heapq.heappush(heap, (g2 + 0.8 * (abs(x2 - ax) + abs(y2 - ay)), g2, s2))
        if not vf[r] or tree[li][r]:
            pass
        if not vf[r]:
            for lj in range(nl):
                if lj == li:
                    continue
                if flat[lj][r] and not tree[lj][r]:
                    continue
                s2 = lj * N + r
                g2 = g + via_cost
                if g2 < dist.get(s2, 1e18):
                    dist[s2] = g2
                    parent[s2] = s
                    heapq.heappush(heap, (g2 + 0.8 * (abs(cx - ax) + abs(cy - ay)), g2, s2))
    return None


stats = {}
for name in POWER:
    if name not in nets or time.monotonic() - t0 > budget:
        continue
    cls = ns.GetEffectiveNetClass(name)
    w = int(cls.GetTrackWidth() or 0.4 * MM)
    c = max(int(cls.GetClearance() or 0), int(ds.m_MinClearance))
    via_d = int(cls.GetViaDiameter() or 1.0 * MM)
    via_dr = int(cls.GetViaDrill() or 0.5 * MM)
    blk, vblk = build(name, w, c, via_d)
    npads = [p for p in pads if p.GetNetname() == name]
    pos = np.array([[p.GetPosition().x, p.GetPosition().y] for p in npads], float)
    tree = [np.zeros(N, np.uint8) for _ in range(nl)]

    def pad_cells(p):
        bx = p.GetBoundingBox()
        x0, y0 = cell(bx.GetX(), bx.GetY())
        x1, y1 = cell(bx.GetRight(), bx.GetBottom())
        pc = cell(p.GetPosition().x, p.GetPosition().y)
        out = []
        for i, l in enumerate(layers):
            if not p.GetLayerSet().Contains(l):
                continue
            for yy in range(max(0, y0), min(H, y1 + 1)):
                for xx in range(max(0, x0), min(W, x1 + 1)):
                    if not blk[i][yy, xx]:
                        out.append((abs(xx - pc[0]) + abs(yy - pc[1]), i, xx, yy))
        out.sort()
        return [(i, xx, yy) for _, i, xx, yy in out[:12]]

    def add_tree(p):
        for i, xx, yy in pad_cells(p):
            tree[i][yy * W + xx] = 1

    done = {0}
    add_tree(npads[0])
    ok = fail = 0
    nsegs0 = len(laid)
    while len(done) < len(npads) and time.monotonic() - t0 < budget:
        rem = [k for k in range(len(npads)) if k not in done]
        dn = list(done)
        dm = ((pos[rem][:, None, :] - pos[dn][None, :, :]) ** 2).sum(2)
        k_i, j_i = np.unravel_index(np.argmin(dm), dm.shape)
        k, j = rem[k_i], dn[j_i]
        srcs = pad_cells(npads[k])
        if not srcs:
            fail += 1
            done.add(k)
            continue
        path = astar(blk, vblk, srcs, tree, cell(*pos[j]), 20.0, 400000)
        done.add(k)
        if not path:
            fail += 1
            continue
        ok += 1
        path = path[::-1]
        # pad centre stub + segments
        pk = npads[k].GetPosition()
        pts = [(path[0][0], pk.x, pk.y)]
        for li, cx, cy in path:
            pts.append((li, ox + cx * pitch, oy + cy * pitch))
        newseg, newvia = [], []
        for a, b in zip(pts, pts[1:]):
            if a[0] != b[0]:
                newvia.append((b[1], b[2]))
            elif (a[1], a[2]) != (b[1], b[2]):
                newseg.append([a[0], a[1], a[2], b[1], b[2]])
        # merge collinear
        merged = []
        for sg in newseg:
            if merged and merged[-1][0] == sg[0] and merged[-1][3:] == sg[1:3]:
                m = merged[-1]
                if (m[3] - m[1]) * (sg[4] - sg[2]) == (m[4] - m[2]) * (sg[3] - sg[1]):
                    m[3], m[4] = sg[3], sg[4]
                    continue
            merged.append(sg)
        for li, ax, ay, bx2, by2 in merged:
            laid.append((li, int(ax), int(ay), int(bx2), int(by2), w, name))
            capsule_arrs = None
        for x, y in newvia:
            laid_vias.append((int(x), int(y), via_d, name))
        # grow the tree with the new copper cells (own copper is passable)
        for li, cx, cy in path:
            tree[li][cy * W + cx] = 1
        add_tree(npads[k])
        # pcbnew objects
        for li, ax, ay, bx2, by2 in merged:
            tr = pcbnew.PCB_TRACK(board)
            tr.SetStart(V(ax, ay)); tr.SetEnd(V(bx2, by2)); tr.SetWidth(w)
            tr.SetLayer(layers[li]); tr.SetNet(nets[name])
            board.Add(tr)
        for x, y in newvia:
            v = pcbnew.PCB_VIA(board)
            v.SetPosition(V(x, y)); v.SetWidth(via_d); v.SetDrill(via_dr)
            v.SetNet(nets[name]); v.SetViaType(pcbnew.VIATYPE_THROUGH)
            board.Add(v)
    stats[name] = {"pads": len(npads), "joined": ok, "failed": fail, "left_unvisited": len(npads) - len(done),
                   "segs": len(laid) - nsegs0, "t": round(time.monotonic() - t0, 1)}
    print(name, stats[name], file=sys.stderr, flush=True)
pcbnew.SaveBoard(dst, board)
print(json.dumps({"power": POWER, "time_s": round(time.monotonic() - t0, 1), "nets": stats}))
