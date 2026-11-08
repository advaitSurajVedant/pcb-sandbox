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
D = ROOT / "runs/builder/e420/s2" / SHORT
D.mkdir(parents=True, exist_ok=True)
MM = 1e6
R = 5
MARGIN = 8.0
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


cur = BASE
c_base = count(opens(BASE))
out = dict(board=SHORT, route_s=ROUTE_S, opens_before=sum(c_base.values()), v63_kicad_missing=KM0, repairs=[])
targets = [o for o in AUT["list"] if o["class"] == "wires"]
TAGJ = SHORT
if len(sys.argv) > 3:
    cur = Path(sys.argv[2]); targets = targets[int(sys.argv[3]):]; TAGJ = SHORT + '_b'
for ti, o0 in enumerate(targets):
    net = o0["net"]; t0 = time.time()
    row = dict(net=net, class_=o0["class"], blockers=o0.get("blockers", [])[:8], rungs=[], closed=False)
    line = (o0["a"], o0["b"])
    BOX[:] = [min(line[0][0], line[1][0]) - MARGIN, min(line[0][1], line[1][1]) - MARGIN,
              max(line[0][0], line[1][0]) + MARGIN, max(line[0][1], line[1][1]) + MARGIN]
    try:
        # find the current open object for this net (the board may have changed)
        now = [o for o in opens(cur) if o["net"] == net]
        if not now:
            row["closed"] = True; row["note"] = "already closed"; out["repairs"].append(row); continue
        o = max(now, key=lambda o: o["length"]); line = (o["a"], o["b"])
        cnt0 = count(opens(cur))
        lifted = set(); stage = cur
        for rung in range(4):
            if rung == 0:
                cands = [set()]
            else:
                # candidate blockers: nets with copper near the line, autopsy's blockers first
                bd = pcbnew.LoadBoard(str(stage)); cn = {}
                for t in bd.GetTracks():
                    nm = t.GetNetname()
                    if nm and nm != net and nm not in lifted and near(t, line[0], line[1], R + 1):
                        cn[nm] = cn.get(nm, 0) + 1
                order = sorted(cn, key=lambda c: (c not in row["blockers"], -cn[c]))[:6]
                cands = [lifted | {c} for c in order]
            accepted = None; adv = None
            for cs_set in cands:
                rg = dict(set=sorted(cs_set), accepted=False)
                row["rungs"].append(rg)
                if cs_set:
                    base_lift = lift_local(stage, "t_%s_%d" % (net[:12].replace("/", "_"), rung), cs_set, line, R + 1)
                else:
                    base_lift = stage
                soft = old_copper(Fin(str(base_lift), str(inp)), stage, cs_set, line, R) if cs_set else None
                lst = [x for x in opens(base_lift) if x["net"] == net or x["net"] in cs_set]
                tasks = [(x, soft) for x in lst if x["net"] == net] + \
                        [(x, None) for x in sorted([x for x in lst if x["net"] != net], key=lambda x: -x["length"])]
                dst = D / ("r_%s_%d_%d.kicad_pcb" % (net[:12].replace("/", "_"), rung, len(cs_set)))
                n = lay_write(base_lift, dst, tasks)
                nd, km = drc(dst)
                nowc = count(opens(dst))
                lost = {k: v - cnt0.get(k, 0) for k, v in nowc.items() if k != net and v > cnt0.get(k, 0)}
                rg.update(laid=n, of=len(tasks), new_drc=nd, kicad_missing=km, lost=lost, net_open=nowc.get(net, 0))
                if nd or lost or km > KM0:
                    rg["undone"] = "drc/lost/km"
                    continue
                if nowc.get(net, 0) < cnt0.get(net, 0):
                    rg["accepted"] = True; accepted = (dst, cs_set); break
                # rung is clean but the net is still open: keep it as the new stage only if the lifted net is whole again
                if not any(k in cs_set and v > cnt0.get(k, 0) for k, v in nowc.items()):
                    rg["clean_not_closed"] = True
                    if adv is None:
                        adv = cs_set
            if not accepted:
                if adv is None:
                    break
                lifted = adv
                continue
            stage, lifted = accepted
            row["closed"] = True
            break
        if row["closed"]:
            cur = stage
        row["wall_s"] = round(time.time() - t0, 1)
        row["frac_of_route"] = round(row["wall_s"] / ROUTE_S, 4)
    except Exception as e:  # noqa
        import traceback; traceback.print_exc()
        row["error"] = repr(e)[:200]
        row["wall_s"] = round(time.time() - t0, 1)
    out["repairs"].append(row)
    print(json.dumps({k: v for k, v in row.items() if k != "rungs"}), flush=True)
    json.dump(out, open(D.parent / ('s2_' + TAGJ + ".json"), "w"), indent=1, default=str)

fin = D / "final.kicad_pcb"
shutil.copy(cur, fin)
for ext in (".kicad_pro", ".kicad_dru"):
    if cur.with_suffix(ext).exists():
        shutil.copy(cur.with_suffix(ext), fin.with_suffix(ext))
nd, km = drc(fin)
c_end = count(opens(fin))
out.update(opens_after=sum(c_end.values()), final_new_drc=nd, final_kicad_missing=km,
           lost={k: v - c_base.get(k, 0) for k, v in c_end.items() if v > c_base.get(k, 0)})
json.dump(out, open(D.parent / ('s2_' + TAGJ + ".json"), "w"), indent=1, default=str)
print(json.dumps({k: v for k, v in out.items() if k != "repairs"}))
