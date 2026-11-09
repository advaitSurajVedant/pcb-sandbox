"""E471 s1: is there a clean ribbon-wide corridor between karabas fan ends (grid search, 0.05 mm), and does the designer keep the bus together there?
Run: /usr/bin/python3 scripts/e471_s1.py -> runs/builder/e471/s1.json, s1_table.md. No router change, no job.
Sources/goals = free cells within 3 mm of the entry's own pins at each end (any direction: generous). Obstacles = foreign pads (on their layers; TH both),
edge (outside outline + edge line), rule areas; inflated by clearance + half ribbon width. 'fans' mode also blocks 2.5 mm discs round other entries' pins.
Via mode: <=1 layer change, only where a via row (n vias at 1.0 pitch, disc test) fits on both layers."""
import sys, math, json, os, heapq, collections
sys.path.insert(0, ".")
import numpy as np
import pcbnew
from scipy.ndimage import distance_transform_edt, label, binary_dilation
from router.fr_keepout import lane_ribbon_lay as L

R = "runs/eval/fr-keepout@v64-e14-c3/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB/s0/"
INP = R + "input.kicad_pcb"
DES = "runs/fixtures/karabas-nano_karabas-nano-revB/raw.kicad_pcb"
OUT = "runs/builder/e471/"
os.makedirs(OUT, exist_ok=True)
ap = L.ap; mm = pcbnew.ToMM
G = 0.05; CLR = 0.2; TW = 0.15; PITCH = TW + CLR; VD = 0.8; VP = 1.0
ROWS = [("J5-RN5", 0, 4), ("U1-U2 (6)", 4, 10), ("J6-U2", 10, 14), ("RN5-U6", 14, 17), ("J5-U6", 17, 20), ("U1-U2 (4)", 20, 24)]
t = open("runs/builder/e470/s2_table.md").read().splitlines()[2:]
rowsx = [l.split("|")[1:-1] for l in t]
rowsx = [[c.strip() for c in r] for r in rowsx]
board = pcbnew.LoadBoard(INP)
pads = list(board.GetPads())
FL, BL = pcbnew.F_Cu, pcbnew.B_Cu
xs, ys = [], []
for g in board.GetDrawings():
    if g.GetLayer() == pcbnew.Edge_Cuts:
        bb = g.GetBoundingBox(); xs += [mm(bb.GetLeft()), mm(bb.GetRight())]; ys += [mm(bb.GetTop()), mm(bb.GetBottom())]
X0, Y0 = min(xs) - 1, min(ys) - 1
W, H = int((max(xs) + 1 - X0) / G) + 2, int((max(ys) + 1 - Y0) / G) + 2
def rc(x, y): return (int(round((y - Y0) / G)), int(round((x - X0) / G)))
# edge
edge = np.zeros((H, W), bool)
for g in board.GetDrawings():
    if g.GetLayer() != pcbnew.Edge_Cuts: continue
    pts = []
    try:
        sh = g.GetShape()
        if sh == pcbnew.SHAPE_T_SEGMENT:
            a, b = g.GetStart(), g.GetEnd(); n = max(2, int(math.dist((mm(a.x), mm(a.y)), (mm(b.x), mm(b.y))) / G * 1.2))
            pts = [(mm(a.x) + (mm(b.x) - mm(a.x)) * k / n, mm(a.y) + (mm(b.y) - mm(a.y)) * k / n) for k in range(n + 1)]
        else:
            poly = g.GetBoundingBox(); n = 800
            pts = [(mm(g.GetStart().x), mm(g.GetStart().y))]
            if sh == pcbnew.SHAPE_T_ARC or sh == pcbnew.SHAPE_T_CIRCLE:
                c = g.GetCenter(); r = mm(g.GetRadius()) if sh == pcbnew.SHAPE_T_CIRCLE else mm(g.GetRadius())
                a0 = 0 if sh == pcbnew.SHAPE_T_CIRCLE else math.atan2(mm(g.GetStart().y) - mm(c.y), mm(g.GetStart().x) - mm(c.x))
                span = 2 * math.pi if sh == pcbnew.SHAPE_T_CIRCLE else g.GetArcAngle().AsRadians()
                pts = [(mm(c.x) + r * math.cos(a0 + span * k / n), mm(c.y) + r * math.sin(a0 + span * k / n)) for k in range(n + 1)]
            else:
                pts = [(mm(poly.GetLeft()), mm(poly.GetTop())), (mm(poly.GetRight()), mm(poly.GetBottom()))]
    except Exception:
        continue
    for x, y in pts:
        r_, c_ = rc(x, y)
        if 0 <= r_ < H and 0 <= c_ < W: edge[r_, c_] = True
edge = binary_dilation(edge, iterations=1)
lab, _ = label(~edge)
outside = lab == lab[0, 0]
edge_raw = edge | outside
# rule areas
ra = np.zeros((H, W), bool); nra = 0
for z in board.Zones():
    if z.GetIsRuleArea() and z.GetDoNotAllowTracks():
        bb = z.GetBoundingBox(); r0, c0 = rc(mm(bb.GetLeft()), mm(bb.GetTop())); r1, c1 = rc(mm(bb.GetRight()), mm(bb.GetBottom()))
        ra[max(r0, 0):r1 + 1, max(c0, 0):c1 + 1] = True; nra += 1
def padbox(p):
    bb = p.GetBoundingBox(); return (mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom()))
def pref(p): return (p.GetParentFootprint().GetReference(), p.GetNumber())
ENT = []
for name, a, b in ROWS:
    rs = rowsx[a:b]
    nets = [r[0] for r in rs]
    pa = [(r[1].split(".")[0], r[1].split(".")[1]) for r in rs]; pb = [(r[2].split(".")[0], r[2].split(".")[1]) for r in rs]
    ENT.append(dict(name=name, nets=set(nets), pa=pa, pb=pb, n=len(nets)))
pad_by_ref = {pref(p): p for p in pads if p.GetNetname()}
def build(ent, layer, fans):
    m = np.zeros((H, W), bool)
    for p in pads:
        if p.GetNetname() in ent["nets"]: continue
        if not p.IsOnLayer(layer): continue
        x0, y0, x1, y1 = padbox(p); r0, c0 = rc(x0, y0); r1, c1 = rc(x1, y1)
        m[max(r0, 0):r1 + 1, max(c0, 0):c1 + 1] = True
    m |= edge_raw | ra
    return m
def pins_xy(lst):
    out = []
    for k in lst:
        p = pad_by_ref.get(k)
        if p is not None: out.append((mm(p.GetPosition().x), mm(p.GetPosition().y)))
    return out
def astar(free, src, dst):
    gc = np.argwhere(dst); cen = gc.mean(0); rad = float(np.hypot(*(gc - cen).T).max())
    dist = {}; pq = []
    for r, c in np.argwhere(src):
        dist[(r, c)] = 0.0; heapq.heappush(pq, (0.0, 0.0, int(r), int(c)))
    D = [(-1, 0, 1), (1, 0, 1), (0, -1, 1), (0, 1, 1), (-1, -1, 1.4142), (-1, 1, 1.4142), (1, -1, 1.4142), (1, 1, 1.4142)]
    while pq:
        f, g, r, c = heapq.heappop(pq)
        if dist.get((r, c), 1e18) < g - 1e-9: continue
        if dst[r, c]: return g * G
        for dr, dc, w in D:
            nr, nc = r + dr, c + dc
            if 0 <= nr < H and 0 <= nc < W and free[nr, nc]:
                ng = g + w
                if ng < dist.get((nr, nc), 1e18):
                    dist[(nr, nc)] = ng
                    h = max(0.0, math.hypot(nr - cen[0], nc - cen[1]) - rad)
                    heapq.heappush(pq, (ng + h, ng, nr, nc))
    return None
def astar_via(freeF, freeB, viaok, src, dst):
    """states (layer, used). one layer change where viaok."""
    gc = np.argwhere(dst); cen = gc.mean(0); rad = float(np.hypot(*(gc - cen).T).max())
    fr = (freeF, freeB); dist = {}; pq = []
    for l in (0, 1):
        for r, c in np.argwhere(src & fr[l]):
            dist[(l, 0, int(r), int(c))] = 0.0; heapq.heappush(pq, (0.0, 0.0, l, 0, int(r), int(c)))
    D = [(-1, 0, 1), (1, 0, 1), (0, -1, 1), (0, 1, 1), (-1, -1, 1.4142), (-1, 1, 1.4142), (1, -1, 1.4142), (1, 1, 1.4142)]
    while pq:
        f, g, l, u, r, c = heapq.heappop(pq)
        if dist.get((l, u, r, c), 1e18) < g - 1e-9: continue
        if dst[r, c]: return g * G, u
        if u == 0 and viaok[r, c] and fr[1 - l][r, c]:
            k = (1 - l, 1, r, c)
            if g < dist.get(k, 1e18): dist[k] = g; heapq.heappush(pq, (g + 0, g, 1 - l, 1, r, c))
        for dr, dc, w in D:
            nr, nc = r + dr, c + dc
            if 0 <= nr < H and 0 <= nc < W and fr[l][nr, nc]:
                ng = g + w; k = (l, u, nr, nc)
                if ng < dist.get(k, 1e18):
                    dist[k] = ng
                    h = max(0.0, math.hypot(nr - cen[0], nc - cen[1]) - rad)
                    heapq.heappush(pq, (ng + h, ng, l, u, nr, nc))
    return None
def disc(shape_pts, rmm):
    m = np.zeros((H, W), bool)
    for x, y in shape_pts:
        r, c = rc(x, y)
        if 0 <= r < H and 0 <= c < W: m[r, c] = True
    return distance_transform_edt(~m) * G <= rmm
res = []
for ei, ent in enumerate(ENT):
    n = ent["n"]; half = ((n - 1) * PITCH + TW) / 2 + CLR
    pa, pb = pins_xy(ent["pa"]), pins_xy(ent["pb"])
    other = []
    for ej, e2 in enumerate(ENT):
        if ej == ei: continue
        mine = set(ent["pa"]) | set(ent["pb"])
        other += pins_xy([k for k in e2["pa"] + e2["pb"] if k not in mine])
    rv = (n - 1) * VP / 2 + VD / 2 + CLR
    raw = {l: build(ent, l, False) for l in (FL, BL)}
    row = dict(entry=ent["name"], n=n, half_mm=round(half, 2))
    srcd, dstd = disc(pa, 3.0), disc(pb, 3.0)
    for mode in ("base", "fans"):
        fan = disc(other, 2.5) if mode == "fans" else np.zeros((H, W), bool)
        free = {}
        for l in (FL, BL):
            bl = raw[l] | fan if True else raw[l]
            free[l] = distance_transform_edt(~raw[l]) * G > half
            if mode == "fans": free[l] &= ~fan
        both = raw[FL] | raw[BL]
        viaok = (distance_transform_edt(~both) * G > rv) & free[FL] & free[BL]
        for ln, l in (("F", FL), ("B", BL)):
            s, d = srcd & free[l], dstd & free[l]
            ok = bool(s.any() and d.any())
            if ok:
                lab2, _ = label(free[l], structure=np.ones((3, 3)))
                ok = bool(set(np.unique(lab2[s])) & set(np.unique(lab2[d])) - {0})
            row["%s_%s" % (mode, ln)] = astar(free[l], s, d) if ok else None
        s = srcd & (free[FL] | free[BL]); d = dstd & (free[FL] | free[BL])
        # quick reachability on the union graph is approximate; run search directly (bounded by free cells)
        r_ = astar_via(free[FL], free[BL], viaok, s, d) if (s.any() and d.any()) else None
        row["%s_V" % mode] = None if r_ is None else (round(r_[0], 1), r_[1])
        for ln in ("F", "B"):
            v = row["%s_%s" % (mode, ln)]
            if v is not None: row["%s_%s" % (mode, ln)] = round(v, 1)
    row["straight_mm"] = round(math.dist(np.mean(pa, 0), np.mean(pb, 0)), 1) if pa and pb else None
    res.append(row); print(row, flush=True)
# designer
db = pcbnew.LoadBoard(DES)
tr = collections.defaultdict(list)
for t_ in db.GetTracks():
    if t_.GetClass() == "PCB_TRACK":
        a, b = t_.GetStart(), t_.GetEnd(); tr[t_.GetNetname()].append((mm(a.x), mm(a.y), mm(b.x), mm(b.y), mm(t_.GetWidth()), t_.GetLayer()))
dv = collections.defaultdict(list)
for t_ in db.GetTracks():
    if t_.GetClass() == "PCB_VIA": dv[t_.GetNetname()].append((mm(t_.GetPosition().x), mm(t_.GetPosition().y)))
def pt_seg(px, py, s):
    dx, dy = s[2] - s[0], s[3] - s[1]; l2 = dx * dx + dy * dy
    t = 0 if l2 == 0 else max(0, min(1, ((px - s[0]) * dx + (py - s[1]) * dy) / l2))
    return math.hypot(px - s[0] - t * dx, py - s[1] - t * dy)
for row, ent in zip(res, ENT):
    nets = sorted(ent["nets"]); n = len(nets)
    tot = 0.0; together = 0.0; maxl = 0; split_pts = []; vias = sum(len(dv.get(x, [])) for x in nets)
    lanes_hist = collections.Counter()
    prev_ok = True
    for nm in nets:
        for s in tr.get(nm, []):
            Ls = math.hypot(s[2] - s[0], s[3] - s[1])
            if Ls < 1e-6: continue
            k = max(1, int(Ls / 0.25)); ux, uy = (s[2] - s[0]) / Ls, (s[3] - s[1]) / Ls
            for i in range(k):
                px, py = s[0] + ux * (i + .5) * Ls / k, s[1] + uy * (i + .5) * Ls / k
                lanes = 1
                for nm2 in nets:
                    if nm2 == nm: continue
                    for o in tr.get(nm2, []):
                        if o[5] != s[5]: continue
                        Lo = math.hypot(o[2] - o[0], o[3] - o[1])
                        if Lo < 1e-6 or abs(ux * (o[2] - o[0]) / Lo + uy * (o[3] - o[1]) / Lo) < 0.94: continue
                        if pt_seg(px, py, o) <= max(0.6, 2.5 * (s[4] + 0.15)): lanes += 1; break
                tot += Ls / k
                lanes_hist[lanes] += Ls / k
                if lanes >= 2: together += Ls / k
                maxl = max(maxl, lanes)
    # count once: wire-mm with >=2 members side by side divided by wires in group
    row["designer_wire_mm"] = round(tot, 1); row["designer_together_mm"] = round(together, 1)
    row["designer_together_share"] = round(together / tot, 2) if tot else None
    row["designer_max_lanes"] = maxl; row["designer_full_bus_mm"] = round(lanes_hist.get(n, 0) / n, 1)
    row["designer_vias"] = vias
    row["designer_lane_hist_mm"] = {k: round(v, 1) for k, v in sorted(lanes_hist.items())}
found = lambda r: any(r.get(k) is not None for k in ("base_F", "base_B", "base_V"))
foundf = lambda r: any(r.get(k) is not None for k in ("fans_F", "fans_B", "fans_V"))
split = lambda r: (r["designer_full_bus_mm"] < 0.5 * r["straight_mm"]) if r["straight_mm"] else False
summ = dict(corridor_base=sum(found(r) for r in res), corridor_fans=sum(foundf(r) for r in res), designer_splits=sum(split(r) for r in res), rule_areas=nra, grid=[H, W])
json.dump(dict(summary=summ, rows=res), open(OUT + "s1.json", "w"), indent=1)
f = lambda v: "n" if v is None else (str(v))
with open(OUT + "s1_table.md", "w") as fh:
    fh.write("| entry | n | half-width mm | straight mm | base F | base B | base via | fans F | fans B | fans via | designer wire mm | together share | full-bus mm | max lanes | d vias |\n|" + "---|" * 15 + "\n")
    for r in res:
        fh.write("| %s | %d | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |\n" % (r["entry"], r["n"], r["half_mm"], r["straight_mm"], f(r["base_F"]), f(r["base_B"]), f(r["base_V"]), f(r["fans_F"]), f(r["fans_B"]), f(r["fans_V"]), r["designer_wire_mm"], r["designer_together_share"], r["designer_full_bus_mm"], r["designer_max_lanes"], r["designer_vias"]))
print(json.dumps(summ))
