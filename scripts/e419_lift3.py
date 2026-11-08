"""E419 s1: arm A = lay stuck net with lifted net's old copper as a soft cost, then put lifted net back;
arm B = from E418 s2 output, name the put-back's own blocker (single-net lift test), lift it too, re-lay all.
usage: /usr/bin/python3 scripts/e419_lift3.py <wi> -> runs/builder/e419/w<wi>.json  (scratch, informational)"""
import json, sys, re, time, inspect
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
wi = int(sys.argv[1])
src = (ROOT / "scripts/e414_pairs.py").read_text().split('out = {"sq"')[0]
g = {"__name__": "x", "__file__": str(ROOT / "scripts/e414_pairs.py")}
sys.argv = ["x", str(wi)]
exec(src, g)
E = g["g"]["g"] if "g" in g["g"] and isinstance(g["g"]["g"], dict) else g["g"]
MF, F, R3, lifted, bk = E["MF"], E["F"], E["R3"], E["lifted"], E["bk"]
BASE, inp, A, Fin, NETS = g["BASE"], g["inp"], g["A"], g["Fin"], g["NETS"]
pcbnew, near, MM = g["pcbnew"], g["near"], g["MM"]
D = ROOT / "runs/builder/e419"
D.mkdir(parents=True, exist_ok=True)
ids = {nm: int(i) for i, nm in re.findall(r'^\s*\(net (\d+) "([^"]*)"\)', Path(BASE).read_text(), re.M)}
r00 = A.autopsy(str(BASE), str(inp))
objs = {o["net"]: o for o in r00["list"] if o["net"] in NETS}
import numpy as np
H2H = E["H2H"]
MINW = Fin.lay.__globals__["MINW"]
PEN = 3.0
# soft-cost A*: same search, step cost + cost[L][y][x]
_s = inspect.getsource(MF.astar).replace("def astar(ok,", "def astar_soft(cost, ok,").replace("ng = g + c\n", "ng = g + c + cost[L][yy][xx]\n", 1)
ns = dict(MF.__dict__)
exec(_s, ns)
astar_soft = ns["astar_soft"]


class Fin3(Fin):
    cost_segs = None   # [(layer or None, x1,y1,x2,y2, halfw)] old copper of the lifted net

    def paint(self, net, w, segs, vias):
        super().paint(net, w, segs, vias)
        R = 2 * (self.vdrill or 0.3) / 2 * 2 / 2 * 2 + H2H + 0.02 if False else 2 * ((self.vdrill or 0.3) / 2) + H2H + 0.02
        for gr in self.grids.values():
            ys = gr.y0 + np.arange(gr.H) * gr.g; xs = gr.x0 + np.arange(gr.W) * gr.g
            X, Y = np.meshgrid(xs, ys)
            for x, y in vias:
                gr.vfull[(X - x) ** 2 + (Y - y) ** 2 < R * R] = 10 ** 6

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

    def lay(self, o, site=None, via_cost=MF.VIA_COST):
        if not self.cost_segs:
            return super().lay(o, site, via_cost)
        k = self.idx.get(o["net"])
        pa = self.A._pad_at(self.pads_of.get(k, ()), *o["a"]); pb = self.A._pad_at(self.pads_of.get(k, ()), *o["b"])
        if k is None or pa is None or pb is None:
            return None
        wd = round(max(o["width"], MINW), 4)
        gr = self.grid(wd)
        sa, sb = self._cells(gr, pa, k), self._cells(gr, pb, k)
        if not sa or not sb:
            return None
        BOX = E["BOX"] if "BOX" in E else g["g"]["BOX"]
        xs = [BOX[0], BOX[2], o["a"][0] - 1, o["a"][0] + 1, o["b"][0] - 1, o["b"][0] + 1]
        ys = [BOX[1], BOX[3], o["a"][1] - 1, o["a"][1] + 1, o["b"][1] - 1, o["b"][1] + 1]
        cy0, cx0 = gr.cell(min(xs), min(ys)); cy1, cx1 = gr.cell(max(xs), max(ys))
        cy0, cy1, cx0, cx1 = min(cy0, cy1), max(cy0, cy1) + 1, min(cx0, cx1), max(cx0, cx1) + 1
        ok = [((gr.full[L][cy0:cy1, cx0:cx1] == 0) | (gr.full[L][cy0:cy1, cx0:cx1] == k)).tolist() for L in range(self.nl)]
        vok = ((gr.vfull[cy0:cy1, cx0:cx1] == 0) | (gr.vfull[cy0:cy1, cx0:cx1] == k)).tolist()
        loc = lambda cs: {(L, y - cy0, x - cx0) for L, y, x in cs if cy0 <= y < cy1 and cx0 <= x < cx1}
        st, gl = loc(sa), loc(sb)
        if not st or not gl:
            return None
        path = astar_soft(self.costmap(gr, cy0, cy1, cx0, cx1), ok, vok, self.nl, st, gl, via_cost)
        return self._convert(gr, path, cy0, cx0, pa, pb, wd) if path else None


def lay2(Fn, o):
    return Fn.lay(o) or Fn.lay(o, via_cost=1)


def old_copper(Fn, lift, line, r):
    bd = pcbnew.LoadBoard(str(BASE)); segs = []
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


def lay_all(Fn, ids, stuck, relay, laid, row, pre):
    row[pre + "stuck_laid"] = False
    for o in stuck:
        res = lay2(Fn, o)
        if res:
            ls, _ = MF.lines_for(Fn, ids, o["net"], res); laid.append(ls)
            Fn.paint(Fn.idx[o["net"]], res["w"], res["segs"], res["vias"]); row[pre + "stuck_laid"] = True
    row[pre + "back_total"] = len(relay); row[pre + "back"] = 0
    for o in relay:
        Fn.cost_segs = None
        res = lay2(Fn, o)
        if res:
            ls, _ = MF.lines_for(Fn, ids, o["net"], res); laid.append(ls)
            Fn.paint(Fn.idx[o["net"]], res["w"], res["segs"], res["vias"]); row[pre + "back"] += 1


def finish(dst, cur, laid, row, pre):
    MF.write(dst, cur, laid)
    F._sidecars(lifted, cur); F.refill(cur)
    dd = F.drc(cur); nd = F.vdelta(F.vkeys(dd), bk)
    row[pre + "dangling"] = nd.pop("track_dangling|Track", 0)
    row[pre + "new_drc"] = nd
    row[pre + "kicad_missing"] = sum(R3.open_by_net(dd).values())


def lift_local(srcf, tag, nets, line, r):
    dst = D / (tag + ".kicad_pcb")
    bd = pcbnew.LoadBoard(str(srcf)); n = 0
    for t in list(bd.GetTracks()):
        if t.GetNetname() in nets and near(t, line[0], line[1], r):
            bd.RemoveNative(t); n += 1
    pcbnew.SaveBoard(str(dst), bd); F._sidecars(srcf, dst)
    return dst, n


plan = [("+BATT", {"GND"}), ("NRF_CSN", {"CHUK_P_GND"})]
out = []
for net, lift in plan:
    o0 = objs.get(net)
    if not o0:
        continue
    for r in (2, 5):
        row = {"net": net, "lift": sorted(lift), "r": r}
        t0 = time.time()
        line = (o0["a"], o0["b"])
        try:
            # ---- arm A
            tag = "e419A_w%d_%s_r%d" % (wi, net, r)
            dst, n = g["make"](tag, lift, line, r)
            row["A_lifted_items"] = n
            r0 = A.autopsy(str(dst), str(inp))
            todo = [o for o in r0["list"] if o["net"] == net or o["net"] in lift]
            Fn = Fin3(str(dst), str(inp))
            Fn.cost_segs = old_copper(Fn, lift, line, r)
            laid = []
            lay_all(Fn, ids, [o for o in todo if o["net"] == net],
                    sorted([o for o in todo if o["net"] != net], key=lambda o: -o["length"]), laid, row, "A_")
            finish(dst, D / (tag + "_out.kicad_pcb"), laid, row, "A_")
            row["A_set"] = len(lift)
            # ---- arm B, from the E418 s2 output
            s2 = ROOT / ("runs/builder/e418/e418s2_w%d_%s_r%d_out.kicad_pcb" % (wi, net, r))
            cur = s2; lifted_set = set(lift); extra = []
            for rnd in range(3):
                rr = A.autopsy(str(cur), str(inp))
                fails = [o for o in rr["list"] if o["net"] in lifted_set]
                if not fails:
                    break
                o = max(fails, key=lambda o: o["length"])
                fl = (o["a"], o["b"])
                bd = pcbnew.LoadBoard(str(cur))
                cands = {}
                for t in bd.GetTracks():
                    nm = t.GetNetname()
                    if nm and nm not in NETS and nm not in lifted_set and near(t, fl[0], fl[1], r + 1):
                        cands[nm] = cands.get(nm, 0) + 1
                found = []
                for c in sorted(cands, key=lambda c: -cands[c])[:8]:
                    d1, _ = lift_local(cur, "e419t_w%d" % wi, {c}, fl, r + 1)
                    res = Fin(str(d1), str(inp)).lay(o) or None
                    if res:
                        found.append(c)
                        break
                row["B_round%d" % rnd] = {"failed": "%s %s" % (o["net"], tuple(o["a"])), "cands": len(cands), "blocker": found}
                if not found:
                    break
                extra.append(found[0]); lifted_set.add(found[0])
                dst2, n2 = lift_local(cur, "e419B_w%d_%s_r%d_k%d" % (wi, net, r, rnd), {found[0]}, fl, r + 1)
                r1 = A.autopsy(str(dst2), str(inp))
                relay = sorted([o for o in r1["list"] if o["net"] in lifted_set], key=lambda o: -o["length"])
                Fn = Fin3(str(dst2), str(inp)); laid = []
                lay_all(Fn, ids, [], relay, laid, row, "B_")
                nxt = D / ("e419B_w%d_%s_r%d_out%d.kicad_pcb" % (wi, net, r, rnd))
                finish(dst2, nxt, laid, row, "B_")
                cur = nxt
                if row["B_back"] == row["B_back_total"]:
                    break
            row["B_set"] = len(lifted_set); row["B_extra"] = extra
        except Exception as e:  # noqa: BLE001
            import traceback
            row["error"] = repr(e)[:200]; traceback.print_exc()
        row["s"] = round(time.time() - t0)
        out.append(row)
        print(json.dumps(row), flush=True)
        json.dump(out, open(D / ("w%d.json" % wi), "w"), indent=1, default=str)
