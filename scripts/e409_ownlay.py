"""E409 s1: lay EVERY lifted connection of a lifted Nunchuk square with the maze finisher alone (no Freerouting).
usage: /usr/bin/python3 scripts/e409_ownlay.py <wi> [rev]   -> runs/builder/e409/w<wi>[_rev].json
Opens taken: every open of outC.kicad_pcb whose net is not open on the untouched board. Search window: square + 2 mm,
widened to hold the open's two pins (+1 mm). Other copper fixed, 2 layers, vias allowed."""
import json, shutil, sys, re, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts")); sys.path.insert(0, str(ROOT / "tools"))
import section_route3 as R3  # noqa: E402
import section_score as S  # noqa: E402
import window_clip as W  # noqa: E402
from router.bundle_finish import finish as F  # noqa: E402
from router.learn.viaspot import maze_finisher as MF  # noqa: E402
import pcbnew  # noqa: E402
T0 = time.time()

wi = int(sys.argv[1])
REV = len(sys.argv) > 2
TAG = "w%d%s" % (wi, "_rev" if REV else "")
FIRST = ("MISO", "MOSI", "BOOT0")
name, rd, d, bundles, clear, wins = R3.prep("Nunchuk")
w = ROOT / "runs/builder/e406/Nunchuk" / ("w%d_t300" % wi)
out_dir = ROOT / "runs/builder/e409" / TAG
out_dir.mkdir(parents=True, exist_ok=True)
base, lifted, outC = w / "base.kicad_pcb", w / "lifted.kicad_pcb", w / "outC.kicad_pcb"
inp = rd / "input.kicad_pcb"
bd = F.drc(base)
bk, bopen = F.vkeys(bd), R3.open_by_net(bd)
bb = pcbnew.LoadBoard(str(base))
win = wins[wi]
wb = R3.shrink_box(bb, win)
BOX = [wb[0] - 2, wb[1] - 2, wb[2] + 2, wb[3] + 2]
MINW = pcbnew.ToMM(bb.GetDesignSettings().m_TrackMinWidth) + 0.0001
START = lifted
A = MF.Finisher(str(START), str(inp)).A


class BoxFinisher(MF.Finisher):
    def lay(self, o, site=None, via_cost=MF.VIA_COST):
        k = self.idx.get(o["net"])
        pa = self.A._pad_at(self.pads_of.get(k, ()), *o["a"])
        pb = self.A._pad_at(self.pads_of.get(k, ()), *o["b"])
        if k is None or pa is None or pb is None:
            return None
        wd = round(max(o["width"], MINW), 4)
        gr = self.grid(wd)
        sa, sb = self._cells(gr, pa, k), self._cells(gr, pb, k)
        if not sa or not sb:
            return None
        xs = [BOX[0], BOX[2], o["a"][0] - 1, o["a"][0] + 1, o["b"][0] - 1, o["b"][0] + 1]
        ys = [BOX[1], BOX[3], o["a"][1] - 1, o["a"][1] + 1, o["b"][1] - 1, o["b"][1] + 1]
        cy0, cx0 = gr.cell(min(xs), min(ys))
        cy1, cx1 = gr.cell(max(xs), max(ys))
        cy0, cy1, cx0, cx1 = min(cy0, cy1), max(cy0, cy1) + 1, min(cx0, cx1), max(cx0, cx1) + 1
        ok = [((gr.full[L][cy0:cy1, cx0:cx1] == 0) | (gr.full[L][cy0:cy1, cx0:cx1] == k)).tolist() for L in range(self.nl)]
        vok = ((gr.vfull[cy0:cy1, cx0:cx1] == 0) | (gr.vfull[cy0:cy1, cx0:cx1] == k)).tolist()
        loc = lambda cs: {(L, y - cy0, x - cx0) for L, y, x in cs if cy0 <= y < cy1 and cx0 <= x < cx1}
        st, gl = loc(sa), loc(sb)
        if not st or not gl:
            return None
        path = MF.astar(ok, vok, self.nl, st, gl, via_cost)
        return self._convert(gr, path, cy0, cx0, pa, pb, wd) if path else None


r = A.autopsy(str(START), str(inp))
todo = [o for o in r["list"] if o["net"] not in bopen]
def pri(o):
    return any(f in o["net"] for f in FIRST)
todo.sort(key=lambda o: (not pri(o), -o["length"]))
if REV:
    todo.reverse()
Fn = BoxFinisher(str(START), str(inp))
txt = START.read_text()
ids = {nm: int(i) for i, nm in re.findall(r'^\s*\(net (\d+) "([^"]*)"\)', txt, re.M)}
rows, laid = [], []
cur = out_dir / "cur.kicad_pcb"
for o in todo:
    t = time.time()
    row = {"net": o["net"], "class": o["class"], "mm": round(o["length"], 1)}
    try:
        res = Fn.lay(o)
    except Exception as e:  # noqa: BLE001
        res = None
        row["err"] = "%s %s" % (type(e).__name__, e)
    row["found"] = bool(res)
    if res:
        ls, _ = MF.lines_for(Fn, ids, o["net"], res)
        MF.write(START, cur, [x for x in laid] + [ls])
        F._sidecars(lifted, cur); F.refill(cur)
        dd = F.drc(cur)
        nd = F.vdelta(F.vkeys(dd), bk)
        nd.pop("track_dangling|Track", None)
        row["new_drc"] = nd
        row["vias"] = len(res["vias"])
        if not nd:
            laid.append(ls)
            Fn.paint(Fn.idx[o["net"]], res["w"], res["segs"], res["vias"])
            row["kept"] = True
        else:
            row["kept"] = False
    row["s"] = round(time.time() - t)
    rows.append(row)
outF = out_dir / "outF.kicad_pcb"
MF.write(START, outF, laid)
F._sidecars(lifted, outF); F.refill(outF)
dd = F.drc(outF)
op = R3.open_by_net(dd)
nd = F.vdelta(F.vkeys(dd), bk)
dang = nd.pop("track_dangling|Track", 0)
sdd = S.Side(d, clear)
o0, s0 = R3.sec(sdd, S.Side(W.A.parse_board(base), clear), bundles, win, sum(bopen.values()))
oC, sC = R3.sec(sdd, S.Side(W.A.parse_board(outC), clear), bundles, win, 0)
o1, s1 = R3.sec(sdd, S.Side(W.A.parse_board(outF), clear), bundles, win, sum(op.values()))
rF = A.autopsy(str(outF), str(inp))
res = {"wi": TAG, "order": "rev" if REV else "fwd", "secs": round(time.time()-T0), "base_open": sum(bopen.values()), "todo": len(todo), "laid": len(laid), "rows": rows,
       "kicad_unrouted_after": sum(op.values()), "new_drc": nd, "dangling": dang, "score_base": s0, "score_after": s1,
       "left": [(c["net"], c["class"]) for c in rF["list"]]}
json.dump(res, open(ROOT / "runs/builder/e409" / (TAG + ".json"), "w"), indent=1)
print(json.dumps({k: res[k] for k in ("wi", "secs", "todo", "laid", "kicad_unrouted_after", "new_drc", "score_base", "score_after", "left")}))
