"""E411 s1 (copy of e410_section.py + neighbour lift): E409's section search + via rules (hole-to-hole vs every hole, board edge clearance) + retry orders.
usage: /usr/bin/python3 scripts/e410_section.py <wi> -> runs/builder/e410/w<wi>.json
Scratch only (no router/ change). Reuses scripts/e409_ownlay.py's setup by exec of its head."""
import json, sys, re, math, time
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
wi = int(sys.argv[1])
src = (ROOT / "scripts/e409_ownlay.py").read_text()
head = src.split("r = A.autopsy(str(START)")[0]
g = {"__name__": "x", "__file__": str(ROOT / "scripts/e409_ownlay.py")}
sys.argv = ["x", str(wi)]
exec(head, g)
S = g["S"]
pcbnew = g["pcbnew"]; MF = g["MF"]; F = g["F"]; R3 = g["R3"]
A, START, inp, lifted, bk, bopen = g["A"], g["START"], g["inp"], g["lifted"], g["bk"], g["bopen"]
OUT = ROOT / "runs/builder/e411"; OUT.mkdir(parents=True, exist_ok=True)
mm = pcbnew.ToMM
BOX = g["BOX"]
s2 = json.load(open(ROOT / "runs/builder/e409/s2.json"))
hits = set()
for _r in s2:
    if _r["sq"] == wi:
        hits |= set(_r["hits"])
lifted_nets = set(json.load(open(ROOT / ("runs/builder/e410/w%d.json" % wi)))["todo"])
NB = sorted(hits - lifted_nets)


def cut_nets(routed, dst, win, only):
    bd = pcbnew.LoadBoard(str(routed)); mmf = pcbnew.FromMM; tmm = pcbnew.ToMM
    n = {"tracks": 0, "vias": 0}
    for t in list(bd.GetTracks()):
        if t.GetNetname() not in only:
            continue
        cls = t.GetClass()
        if cls == "PCB_VIA":
            q = t.GetPosition()
            if R3.inside(tmm(q.x), tmm(q.y), win):
                bd.RemoveNative(t); n["vias"] += 1
        elif cls == "PCB_ARC":
            if any(R3.inside(tmm(q.x), tmm(q.y), win) for q in (t.GetStart(), t.GetMid(), t.GetEnd())):
                bd.RemoveNative(t); n["tracks"] += 1
        else:
            s_, e_ = t.GetStart(), t.GetEnd()
            x0, y0, x1, y1 = tmm(s_.x), tmm(s_.y), tmm(e_.x), tmm(e_.y)
            c = S.clip((x0, y0, x1, y1, 0, 0), *win)
            if c is None:
                continue
            dx, dy = x1 - x0, y1 - y0; L2 = dx * dx + dy * dy
            net, lay, wd = t.GetNet(), t.GetLayer(), t.GetWidth()
            pieces = []
            if L2 >= 1e-12:
                ta = ((c[0] - x0) * dx + (c[1] - y0) * dy) / L2; tb = ((c[2] - x0) * dx + (c[3] - y0) * dy) / L2
                if ta > 1e-4: pieces.append((x0, y0, x0 + dx * ta, y0 + dy * ta))
                if tb < 1 - 1e-4: pieces.append((x0 + dx * tb, y0 + dy * tb, x1, y1))
            bd.RemoveNative(t); n["tracks"] += 1
            for pc in pieces:
                q = pcbnew.PCB_TRACK(bd)
                q.SetStart(pcbnew.VECTOR2I(mmf(pc[0]), mmf(pc[1]))); q.SetEnd(pcbnew.VECTOR2I(mmf(pc[2]), mmf(pc[3])))
                q.SetLayer(lay); q.SetWidth(wd); q.SetNet(net); bd.Add(q)
    pcbnew.SaveBoard(str(dst), bd); F._sidecars(routed, dst)
    return n


START = OUT / ("lifted2_w%d.kicad_pcb" % wi)
NCUT = cut_nets(lifted, START, BOX, set(NB))
print("neighbours", NB, NCUT, flush=True)
A = MF.Finisher(str(START), str(inp)).A
from router.fr_keepout.keepout import board_minima  # noqa: E402
mins = board_minima(str(lifted.with_suffix(".kicad_pro")))
H2H = mins.get("min_hole_to_hole") or 0.25
try:
    H2H = json.load(open(lifted.with_suffix(".kicad_pro")))["board"]["design_settings"]["rules"]["min_hole_to_hole"]
except Exception:  # noqa: BLE001
    pass
EDGE = mins["min_copper_edge_clearance"] or 0.3
lb = pcbnew.LoadBoard(str(START))
holes = []  # (x, y, drill radius)
for p in lb.GetPads():
    d = p.GetDrillSize()
    if max(d.x, d.y) > 0:
        c = p.GetPosition(); holes.append((mm(c.x), mm(c.y), mm(max(d.x, d.y)) / 2))
for t in lb.GetTracks():
    if t.GetClass() == "PCB_VIA":
        c = t.GetPosition(); holes.append((mm(c.x), mm(c.y), mm(t.GetDrill()) / 2))
edge = []
ol = pcbnew.SHAPE_POLY_SET()
lb.GetBoardPolygonOutlines(ol)
for oi in range(ol.OutlineCount()):
    c = ol.COutline(oi)
    n = c.PointCount()
    for i in range(n):
        a, b = c.CPoint(i), c.CPoint((i + 1) % n)
        edge.append((mm(a.x), mm(a.y), mm(b.x), mm(b.y)))


class Fin(g["BoxFinisher"]):
    def grid(self, w):
        new = w not in self.grids
        gr = super().grid(w)
        if new:
            vr = self.vsize / 2; vd = (self.vdrill or 0.3) / 2
            ys = gr.y0 + np.arange(gr.H) * gr.g; xs = gr.x0 + np.arange(gr.W) * gr.g
            X, Y = np.meshgrid(xs, ys)
            bad = np.zeros(X.shape, bool)
            for hx, hy, hr in holes:
                R = vd + hr + H2H
                bad |= (X - hx) ** 2 + (Y - hy) ** 2 < R * R
            for ax, ay, bx, by in edge:
                dx, dy = bx - ax, by - ay; L = dx * dx + dy * dy or 1e-9
                t = np.clip(((X - ax) * dx + (Y - ay) * dy) / L, 0, 1)
                bad |= np.hypot(X - ax - t * dx, Y - ay - t * dy) < vr + EDGE
            gr.vfull[bad] = 10 ** 6
        return gr


r0 = A.autopsy(str(START), str(inp))
todo0 = [o for o in r0["list"] if o["net"] not in bopen]
txt = START.read_text()
ids = {nm: int(i) for i, nm in re.findall(r'^\s*\(net (\d+) "([^"]*)"\)', txt, re.M)}
FIRST = ("MISO", "MOSI", "BOOT0")
pri = lambda o: any(f in o["net"] for f in FIRST)


def run(order, tag):
    Fn = Fin(str(START), str(inp))
    laid, rows = [], []
    cur = OUT / ("cur_w%d.kicad_pcb" % wi)
    for o in order:
        res = Fn.lay(o)
        row = {"net": o["net"], "found": bool(res), "kept": False}
        if res:
            ls, _ = MF.lines_for(Fn, ids, o["net"], res)
            MF.write(START, cur, laid + [ls]); F._sidecars(lifted, cur); F.refill(cur)
            nd = F.vdelta(F.vkeys(F.drc(cur)), bk); nd.pop("track_dangling|Track", None)
            row["new_drc"] = nd
            if not nd:
                laid.append(ls); Fn.paint(Fn.idx[o["net"]], res["w"], res["segs"], res["vias"]); row["kept"] = True
        rows.append(row)
    return laid, rows


NBS = set(NB)
orders = {"e409": sorted(todo0, key=lambda o: (not pri(o), -o["length"])),
          "longest": sorted(todo0, key=lambda o: -o["length"]),
          "shortest": sorted(todo0, key=lambda o: o["length"]),
          "nbfirst": sorted(todo0, key=lambda o: (o["net"] not in NBS, -o["length"]))}
results, best = {}, None
for tag, od in orders.items():
    t = time.time()
    laid, rows = run(od, tag)
    results[tag] = {"laid": len(laid), "rows": rows, "s": round(time.time() - t)}
    print(tag, len(laid), "of", len(od), flush=True)
    if best is None or len(laid) > best[1]:
        best = (tag, len(laid), laid, rows)
failed = {r["net"] for r in best[3] if not r["kept"]}
od = sorted(todo0, key=lambda o: (o["net"] not in failed, -o["length"]))
laid, rows = run(od, "failedfirst")
results["failedfirst"] = {"laid": len(laid), "rows": rows}
print("failedfirst", len(laid), flush=True)
if len(laid) > best[1]:
    best = ("failedfirst", len(laid), laid, rows)
outF = OUT / ("w%d_out.kicad_pcb" % wi)
MF.write(START, outF, best[2]); F._sidecars(lifted, outF); F.refill(outF)
dd = F.drc(outF); nd = F.vdelta(F.vkeys(dd), bk); dang = nd.pop("track_dangling|Track", 0)
op = R3.open_by_net(dd)
res = {"sq": wi, "todo": [o["net"] for o in todo0], "e409_laid": None, "best": best[0], "laid": best[1],
       "unlaid": [r["net"] for r in best[3] if not r["kept"]], "kicad_unrouted_after": sum(op.values()),
       "new_drc": nd, "dangling": dang, "orders": {k: v["laid"] for k, v in results.items()}, "rows": best[3],
       "nb": NB, "nb_cut": NCUT, "todo_n": len(todo0), "base_open": sum(bopen.values()),
       "nb_lost": [r["net"] for r in best[3] if not r["kept"] and r["net"] in NBS], "H2H": H2H, "EDGE": EDGE, "holes": len(holes)}
json.dump(res, open(OUT / ("w%d.json" % wi), "w"), indent=1)
print(json.dumps({k: res[k] for k in ("sq", "best", "laid", "unlaid", "kicad_unrouted_after", "new_drc", "orders")}))
