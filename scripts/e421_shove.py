"""E420 s1: on a v63 run-3 routed board, for every wires-caused open run the lift ladder (soft-cost lay of the stuck net,
then lift one named blocker net near the line, up to set 3), KiCad DRC after every rung against the v63 board; a rung that
adds any DRC error (not dangling) or loses a connection elsewhere is undone. Builder script, no router change.
usage: python3 scripts/e420_ladder.py <short> -> runs/builder/e420/<short>.json   (short: nunchuk | poncho | pslab)"""
import json, sys, re, time, math, shutil, inspect
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "scripts", ROOT / "tools"):
    sys.path.insert(0, str(p))
import section_route3 as R3  # noqa: E402
from router.bundle_finish import finish as F  # noqa: E402
from router.learn.viaspot import maze_finisher as MF  # noqa: E402
from router.fr_keepout.keepout import board_minima  # noqa: E402
import pcbnew  # noqa: E402

SHORT = sys.argv[1]
BOARDS = {"nunchuk": "nunchuk_rf_hw_NunchukRF_V3", "poncho": "ponchoeduciaaiot_ponchoeduciaaiot", "pslab": "kitspace_PSLab"}
AUT = json.load(open(ROOT / ("runs/autopsy/fr-keepout@v63-e14-c3/dev-v2-rs2/pcbench__%s.json" % BOARDS[SHORT])))
BASE = ROOT / AUT["routed"]
inp = ROOT / AUT["input"]
ROUTE_S = AUT["runtime_s"]
D = ROOT / "runs/builder/e421/s1" / SHORT
D.mkdir(parents=True, exist_ok=True)
MM = 1e6
R = 5
MARGIN = float(sys.argv[4]) if len(sys.argv) > 4 else 8.0
WHOLE = True
MF.MAX_EXPAND = 10 ** 9
A = MF.Finisher(str(BASE), str(inp)).A
bb = pcbnew.LoadBoard(str(BASE))
MINW = pcbnew.ToMM(bb.GetDesignSettings().m_TrackMinWidth) + 0.0001
mins = board_minima(str(BASE.with_suffix(".kicad_pro")))
H2H = mins.get("min_hole_to_hole") or 0.25
try:
    H2H = json.load(open(BASE.with_suffix(".kicad_pro")))["board"]["design_settings"]["rules"]["min_hole_to_hole"]
except Exception:  # noqa: BLE001
    pass
EDGE = mins["min_copper_edge_clearance"] or 0.3
mm = pcbnew.ToMM
holes, edge = [], []
for p in bb.GetPads():
    d = p.GetDrillSize()
    if max(d.x, d.y) > 0:
        c = p.GetPosition(); holes.append((mm(c.x), mm(c.y), mm(max(d.x, d.y)) / 2))
for t in bb.GetTracks():
    if t.GetClass() == "PCB_VIA":
        c = t.GetPosition(); holes.append((mm(c.x), mm(c.y), mm(t.GetDrill()) / 2))
ol = pcbnew.SHAPE_POLY_SET(); bb.GetBoardPolygonOutlines(ol)
for oi in range(ol.OutlineCount()):
    c = ol.COutline(oi); n = c.PointCount()
    for i in range(n):
        a, b = c.CPoint(i), c.CPoint((i + 1) % n)
        edge.append((mm(a.x), mm(a.y), mm(b.x), mm(b.y)))
PEN = 3.0
BOX = [0, 0, 0, 0]
_s = inspect.getsource(MF.astar).replace("def astar(ok,", "def astar_soft(cost, ok,").replace("ng = g + c\n", "ng = g + c + cost[L][yy][xx]\n", 1)
ns = dict(MF.__dict__); exec(_s, ns); astar_soft = ns["astar_soft"]


class Fin(MF.Finisher):
    cost_segs = None

    def grid(self, w):
        new = w not in self.grids
        gr = super().grid(w)
        if new:
            vr = self.vsize / 2; vd = (self.vdrill or 0.3) / 2
            ys = gr.y0 + np.arange(gr.H) * gr.g; xs = gr.x0 + np.arange(gr.W) * gr.g
            X, Y = np.meshgrid(xs, ys)
            bad = np.zeros(X.shape, bool)
            for hx, hy, hr in holes:
                Rr = vd + hr + H2H
                bad |= (X - hx) ** 2 + (Y - hy) ** 2 < Rr * Rr
            for ax, ay, bx, by in edge:
                dx, dy = bx - ax, by - ay; L = dx * dx + dy * dy or 1e-9
                t = np.clip(((X - ax) * dx + (Y - ay) * dy) / L, 0, 1)
                bad |= np.hypot(X - ax - t * dx, Y - ay - t * dy) < vr + EDGE
            gr.vfull[bad] = 10 ** 6
        return gr

    def paint(self, net, w, segs, vias):
        super().paint(net, w, segs, vias)
        Rr = 2 * ((self.vdrill or 0.3) / 2) + H2H + 0.02
        for gr in self.grids.values():
            ys = gr.y0 + np.arange(gr.H) * gr.g; xs = gr.x0 + np.arange(gr.W) * gr.g
            X, Y = np.meshgrid(xs, ys)
            for x, y in vias:
                gr.vfull[(X - x) ** 2 + (Y - y) ** 2 < Rr * Rr] = 10 ** 6

    def costmap(self, gr, cy0, cy1, cx0, cx1):
        ys = gr.y0 + np.arange(cy0, cy1) * gr.g; xs = gr.x0 + np.arange(cx0, cx1) * gr.g
        X, Y = np.meshgrid(xs, ys)
        cm = [np.zeros(X.shape) for _ in range(self.nl)]
        for L, ax, ay, bx, by, hw in self.cost_segs or []:
            dx, dy = bx - ax, by - ay; L2 = dx * dx + dy * dy or 1e-9
            t = np.clip(((X - ax) * dx + (Y - ay) * dy) / L2, 0, 1)
            m = np.hypot(X - ax - t * dx, Y - ay - t * dy) <= hw
            for l in (range(self.nl) if L is None else [L]):
                cm[l][m] = PEN
        return [c.tolist() for c in cm]

    def lay1(self, o, via_cost=MF.VIA_COST):
        k = self.idx.get(o["net"])
        pa = self.A._pad_at(self.pads_of.get(k, ()), *o["a"]); pb = self.A._pad_at(self.pads_of.get(k, ()), *o["b"])
        if k is None or pa is None or pb is None:
            return None
        wd = round(max(o["width"], MINW), 4)
        gr = self.grid(wd)
        sa, sb = self._cells(gr, pa, k), self._cells(gr, pb, k)
        if not sa or not sb:
            return None
        xs = [BOX[0], BOX[2], o["a"][0] - 1, o["a"][0] + 1, o["b"][0] - 1, o["b"][0] + 1]
        ys = [BOX[1], BOX[3], o["a"][1] - 1, o["a"][1] + 1, o["b"][1] - 1, o["b"][1] + 1]
        cy0, cx0 = gr.cell(min(xs), min(ys)); cy1, cx1 = gr.cell(max(xs), max(ys))
        cy0, cy1, cx0, cx1 = min(cy0, cy1), max(cy0, cy1) + 1, min(cx0, cx1), max(cx0, cx1) + 1
        if WHOLE:
            cy0, cx0, cy1, cx1 = 0, 0, gr.H, gr.W
        ok = [((gr.full[L][cy0:cy1, cx0:cx1] == 0) | (gr.full[L][cy0:cy1, cx0:cx1] == k)).tolist() for L in range(self.nl)]
        vok = ((gr.vfull[cy0:cy1, cx0:cx1] == 0) | (gr.vfull[cy0:cy1, cx0:cx1] == k)).tolist()
        loc = lambda cs: {(L, y - cy0, x - cx0) for L, y, x in cs if cy0 <= y < cy1 and cx0 <= x < cx1}
        st, gl = loc(sa), loc(sb)
        if not st or not gl:
            return None
        if self.cost_segs:
            path = astar_soft(self.costmap(gr, cy0, cy1, cx0, cx1), ok, vok, self.nl, st, gl, via_cost)
        else:
            path = MF.astar(ok, vok, self.nl, st, gl, via_cost)
        return self._convert(gr, path, cy0, cx0, pa, pb, wd) if path else None

    def lay(self, o, site=None, via_cost=MF.VIA_COST):
        return self.lay1(o, via_cost) or self.lay1(o, 1)


def segd(p, a, b):
    ax, ay = a; bx, by = b; px, py = p
    dx, dy = bx - ax, by - ay
    t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy or 1)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def near(t, a, b, r):
    if t.GetClass() == "PCB_VIA":
        p = t.GetPosition(); return segd((p.x / MM, p.y / MM), a, b) <= r
    s, e = t.GetStart(), t.GetEnd()
    n = max(2, int(math.hypot(e.x - s.x, e.y - s.y) / (0.5 * MM)))
    for i in range(n + 1):
        if segd(((s.x + (e.x - s.x) * i / n) / MM, (s.y + (e.y - s.y) * i / n) / MM), a, b) <= r:
            return True
    return False


def old_copper(Fn, src, lift, line, r):
    bd = pcbnew.LoadBoard(str(src)); segs = []
    names = list(Fn.b["layers"])
    for t in bd.GetTracks():
        if t.GetNetname() not in lift or not near(t, line[0], line[1], r):
            continue
        if t.GetClass() == "PCB_VIA":
            p = t.GetPosition(); h = pcbnew.ToMM(t.GetWidth()) / 2 + 0.2
            segs.append((None, p.x / MM, p.y / MM, p.x / MM, p.y / MM, h))
        else:
            s, e = t.GetStart(), t.GetEnd()
            try:
                L = names.index(bd.GetLayerName(t.GetLayer()))
            except ValueError:
                L = None
            segs.append((L, s.x / MM, s.y / MM, e.x / MM, e.y / MM, pcbnew.ToMM(t.GetWidth()) / 2 + 0.1))
    return segs


def prune_vias(f, nets, line, r):
    """delete vias whose net has copper on fewer than 2 layers at the via (no through pad there); returns count"""
    bd = pcbnew.LoadBoard(str(f)); n = 0
    zn = {z.GetNetname() for z in bd.Zones()}
    again = True
    while again:
        again = False
        trk = list(bd.GetTracks()); pads = list(bd.GetPads())
        for v in [t for t in trk if t.GetClass() == "PCB_VIA" and t.GetNetname() in nets and near(t, line[0], line[1], r + 3)]:
            p = v.GetPosition(); nm = v.GetNetname(); ls = set(); thru = False
            for q in pads:
                if q.GetNetname() == nm and q.HitTest(p):
                    if q.GetAttribute() != pcbnew.PAD_ATTRIB_SMD:
                        thru = True
                    ls.add(q.GetLayer())
            if thru or nm in zn:
                continue
            for t in trk:
                if t.GetClass() == "PCB_VIA" or t.GetNetname() != nm:
                    continue
                for e in (t.GetStart(), t.GetEnd()):
                    if abs(e.x - p.x) < 1000 and abs(e.y - p.y) < 1000:
                        ls.add(t.GetLayer())
            if len(ls) < 2:
                bd.RemoveNative(v); n += 1; again = True; break
    if n:
        pcbnew.SaveBoard(str(f), bd)
    return n


def lift_local(srcf, tag, nets, line, r):
    dst = D / (tag + ".kicad_pcb")
    bd = pcbnew.LoadBoard(str(srcf)); n = 0
    for t in list(bd.GetTracks()):
        if t.GetNetname() in nets and near(t, line[0], line[1], r):
            bd.RemoveNative(t); n += 1
    pcbnew.SaveBoard(str(dst), bd); F._sidecars(BASE, dst)
    prune_vias(dst, nets, line, r)
    return dst


ids = {nm: int(i) for i, nm in re.findall(r'^\s*\(net (\d+) "([^"]*)"\)', BASE.read_text(), re.M)}
dd0 = F.drc(BASE)
bk = F.vkeys(dd0)
KM0 = sum(R3.open_by_net(dd0).values())


def opens(b):
    r = A.autopsy(str(b), str(inp))
    return r["list"]


def drc(b):
    dd = F.drc(b)
    nd = F.vdelta(F.vkeys(dd), bk); nd.pop("track_dangling|Track", 0)
    return nd, sum(R3.open_by_net(dd).values())


def lay_write(src, dst, tasks):
    """tasks: list of (open, cost_segs or None); lay each in order on src, write dst. returns laid count."""
    Fn = Fin(str(src), str(inp)); laid = []; n = 0
    for o, cs in tasks:
        Fn.cost_segs = cs
        res = Fn.lay(o)
        if res:
            ls, _ = MF.lines_for(Fn, ids, o["net"], res); laid.append(ls)
            Fn.paint(Fn.idx[o["net"]], res["w"], res["segs"], res["vias"]); n += 1
    MF.write(src, dst, laid); F._sidecars(BASE, dst); F.refill(dst)
    return n


def count(lst):
    c = {}
    for o in lst:
        c[o["net"]] = c.get(o["net"], 0) + 1
    return c


BIDS = set()


def lay_relaxed(Fn, o):
    """search with the named blockers' cells passable (cost PEN each); returns res or None"""
    k = Fn.idx[o["net"]]
    pa = Fn.A._pad_at(Fn.pads_of.get(k, ()), *o["a"]); pb = Fn.A._pad_at(Fn.pads_of.get(k, ()), *o["b"])
    wd = round(max(o["width"], MINW), 4); gr = Fn.grid(wd)
    sa, sb = Fn._cells(gr, pa, k), Fn._cells(gr, pb, k)
    bl = [Fn.idx[n] for n in BIDS if n in Fn.idx]
    bi = [i for i in Fn.idx.values() if i != k]
    xs = [BOX[0], BOX[2]]; ys = [BOX[1], BOX[3]]
    cy0, cx0 = gr.cell(min(xs), min(ys)); cy1, cx1 = gr.cell(max(xs), max(ys))
    cy0, cy1, cx0, cx1 = min(cy0, cy1), max(cy0, cy1) + 1, min(cx0, cx1), max(cx0, cx1) + 1
    ok, cost = [], []
    for L in range(Fn.nl):
        f = gr.full[L][cy0:cy1, cx0:cx1]
        isb = np.isin(f, bi)
        ok.append(((f == 0) | (f == k) | isb).tolist()); cost.append((isb * PEN * 3.0 - np.isin(f, bl) * PEN * 2.0).astype(float).tolist())
    vok = ((gr.vfull[cy0:cy1, cx0:cx1] == 0) | (gr.vfull[cy0:cy1, cx0:cx1] == k)).tolist()
    loc = lambda cs: {(L, y - cy0, x - cx0) for L, y, x in cs if cy0 <= y < cy1 and cx0 <= x < cx1}
    st, gl = loc(sa), loc(sb)
    print("relaxed: starts", len(st), "goals", len(gl), "window", cy1 - cy0, cx1 - cx0, "bi", bi, flush=True)
    if not st or not gl:
        return None
    path = astar_soft(cost, ok, vok, Fn.nl, st, gl, MF.VIA_COST)
    return Fn._convert(gr, path, cy0, cx0, pa, pb, wd) if path else None


def closest(p, a, b):
    ax, ay = a; bx, by = b; dx, dy = bx - ax, by - ay
    t = max(0, min(1, ((p[0] - ax) * dx + (p[1] - ay) * dy) / (dx * dx + dy * dy or 1e-9)))
    return (ax + t * dx, ay + t * dy)


def samples(a, b, step=0.1):
    n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / step))
    return [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]


def plan_shoves(Fn, stage, res, bset):
    """blocking segments of the relaxed path: list of dict(track idx, shift needed, room, normal)"""
    bd = pcbnew.LoadBoard(str(stage)); names = list(Fn.b["layers"]); clr = Fn.rules["clearance"]; w = res["w"]
    gr = Fn.grid(w); out = []; vias = 0; cross = 0
    psamp = [(L, p) for L, ax, ay, bx, by in res["segs"] for p in samples((ax, ay), (bx, by))]
    for i, t in enumerate(bd.GetTracks()):
        if t.GetNetname() not in bset:
            continue
        if t.GetClass() == "PCB_VIA":
            c = t.GetPosition(); req = w / 2 + clr + pcbnew.ToMM(t.GetWidth()) / 2
            if any(math.hypot(p[0] - c.x / MM, p[1] - c.y / MM) < req - 0.005 for L, p in psamp):
                vias += 1
            continue
        try:
            L = names.index(bd.GetLayerName(t.GetLayer()))
        except ValueError:
            continue
        s, e = t.GetStart(), t.GetEnd(); a = (s.x / MM, s.y / MM); b = (e.x / MM, e.y / MM)
        tw = pcbnew.ToMM(t.GetWidth()); req = w / 2 + clr + tw / 2
        best = None
        for l2, p in psamp:
            if l2 != L:
                continue
            q = closest(p, a, b); d = math.hypot(q[0] - p[0], q[1] - p[1])
            if best is None or d < best[0]:
                best = (d, p, q)
        if best is None or best[0] >= req - 0.005:
            continue
        d, p, q = best
        if d < 0.02:
            cross += 1; out.append(dict(i=i, net=t.GetNetname(), crossing=True)); continue
        nx, ny = (q[0] - p[0]) / d, (q[1] - p[1]) / d
        need = req - d + 0.03
        room = 0.0
        for step in range(0, 21):
            sh = step * 0.05; ok = True
            for x, y in samples((a[0] + nx * sh, a[1] + ny * sh), (b[0] + nx * sh, b[1] + ny * sh), 0.2):
                cy, cx = gr.cell(x, y)
                if not (0 <= cy < gr.H and 0 <= cx < gr.W) or gr.full[L][cy, cx] not in (0, Fn.idx.get(t.GetNetname())):
                    ok = False; break
            if not ok:
                break
            room = sh
        out.append(dict(i=i, net=t.GetNetname(), layer=L, need=round(need, 3), room=round(room, 2), n=(nx, ny), a=a, b=b))
    return out, vias, cross


def apply_shoves(stage, dst, plan, extra=0.0):
    bd = pcbnew.LoadBoard(str(stage)); trk = list(bd.GetTracks()); n = 0
    for sp in plan:
        if sp.get("crossing"):
            continue
        t = trk[sp["i"]]; d = sp["need"] + extra; nx, ny = sp["n"]
        a, b = sp["a"], sp["b"]; a2 = (a[0] + nx * d, a[1] + ny * d); b2 = (b[0] + nx * d, b[1] + ny * d)
        net, lay, wn = t.GetNet(), t.GetLayer(), t.GetWidth()
        bd.RemoveNative(t)
        for p, q in ((a, a2), (a2, b2), (b2, b)):
            s = pcbnew.PCB_TRACK(bd); s.SetStart(pcbnew.VECTOR2I(int(p[0] * MM), int(p[1] * MM)))
            s.SetEnd(pcbnew.VECTOR2I(int(q[0] * MM), int(q[1] * MM))); s.SetWidth(wn); s.SetLayer(lay); s.SetNet(net)
            bd.Add(s)
        n += 1
    pcbnew.SaveBoard(str(dst), bd); F._sidecars(BASE, dst)
    return n


ids = {nm: int(i) for i, nm in re.findall(r'^\s*\(net (\d+) "([^"]*)"\)', BASE.read_text(), re.M)}
dd0 = F.drc(BASE); bk = F.vkeys(dd0); KM0 = sum(R3.open_by_net(dd0).values())


def opens(b):
    return A.autopsy(str(b), str(inp))["list"]


def count(lst):
    c = {}
    for o in lst:
        c[o["net"]] = c.get(o["net"], 0) + 1
    return c


def drc(b):
    dd = F.drc(b); nd = F.vdelta(F.vkeys(dd), bk); nd.pop("track_dangling|Track", 0)
    return nd, sum(R3.open_by_net(dd).values())


NET = sys.argv[2]; CAP = float(sys.argv[3]) if len(sys.argv) > 3 else 300
t0 = time.time()
o0 = max([o for o in AUT["list"] if o["net"] == NET and o["class"] == "wires"], key=lambda o: o["length"])
cnt0 = count(opens(BASE)); now = [o for o in opens(BASE) if o["net"] == NET]
o = max(now, key=lambda o: o["length"]); line = (o["a"], o["b"])
BOX[:] = [min(line[0][0], line[1][0]) - MARGIN, min(line[0][1], line[1][1]) - MARGIN, max(line[0][0], line[1][0]) + MARGIN, max(line[0][1], line[1][1]) + MARGIN]
BIDS.update(o0.get("blockers", [])[:8])
if not BIDS:
    bd = pcbnew.LoadBoard(str(BASE))
    BIDS.update({t.GetNetname() for t in bd.GetTracks() if t.GetNetname() and t.GetNetname() != NET and near(t, line[0], line[1], 3.0)})
row = dict(board=SHORT, net=NET, route_s=ROUTE_S, blockers=sorted(BIDS), rounds=[], closed=False)
stage = BASE
for rd in range(3):
    if time.time() - t0 > CAP:
        row["note"] = "time cap"; break
    Fn = Fin(str(stage), str(inp)); Fn.cost_segs = None
    res = lay_relaxed(Fn, o)
    if not res:
        row["rounds"].append(dict(note="no relaxed path")); break
    plan, nv, nc = plan_shoves(Fn, stage, res, set(Fn.idx) - {NET})
    r = dict(relaxed_vias=len(res["vias"]), blocking=[{k: v for k, v in p.items() if k in ("net", "need", "room", "crossing", "layer")} for p in plan], via_blockers=nv, crossings=nc)
    row["rounds"].append(r)
    if not plan or all(p.get("crossing") for p in plan):
        r["note"] = "nothing shovable" if plan or nv else "relaxed path has no blocker"; break
    for extra in (0.0, 0.1):
        dst = D / ("s_%s_%d_%d.kicad_pcb" % (NET[:12].replace("/", "_"), rd, int(extra * 10)))
        r["shoved"] = apply_shoves(stage, dst, plan, extra)
        Fn2 = Fin(str(dst), str(inp)); Fn2.cost_segs = None
        res2 = Fn2.lay(o)
        if not res2:
            r.setdefault("lay_fail_extra", []).append(extra); continue
        out = D / ("l_%s_%d_%d.kicad_pcb" % (NET[:12].replace("/", "_"), rd, int(extra * 10)))
        ls, _ = MF.lines_for(Fn2, ids, NET, res2); MF.write(dst, out, [ls]); F._sidecars(BASE, out); F.refill(out)
        nd, km = drc(out); nowc = count(opens(out))
        lost = {k: v - cnt0.get(k, 0) for k, v in nowc.items() if k != NET and v > cnt0.get(k, 0)}
        r.update(extra=extra, new_drc=nd, kicad_missing=km, lost=lost, net_open=nowc.get(NET, 0))
        if not nd and not lost and km <= KM0 and nowc.get(NET, 0) < cnt0.get(NET, 0):
            row["closed"] = True
        break
    if row["closed"] or "extra" in r:
        break
    stage = dst  # keep the shove, look again
row["wall_s"] = round(time.time() - t0, 1); row["frac_of_route"] = round(row["wall_s"] / ROUTE_S, 4)
json.dump(row, open(D.parent / ("s1_%s.json" % NET.replace("/", "_")), "w"), indent=1, default=str)
print(json.dumps(row, default=str)[:1500])
