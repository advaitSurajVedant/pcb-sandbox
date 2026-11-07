"""E406 s2: re-merge saved FR output (w<wi>_t300) two more ways. usage: e406_merge.py <wi> -> w<wi>_t300/arm{B,C}.json
B: FR copper clipped exactly at the box edge, cut ends joined to nearest same-net same-layer outside copper end (<=3 mm).
C: all FR copper of the lifted nets on the whole board kept (imp.kicad_pcb as is)."""
import json, math, shutil, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import window_clip as W  # noqa: E402
import section_route3 as R3  # noqa: E402
import section_score as S  # noqa: E402
from router.bundle_finish import finish as F  # noqa: E402
import pcbnew  # noqa: E402

wi = int(sys.argv[1])
short = "Nunchuk"
name, rd, d, bundles, clear, wins = R3.prep(short)
w = R3.ROOT / "runs/builder/e406" / short / ("w%d_t300" % wi)
base, lifted, imp = w / "base.kicad_pcb", w / "lifted.kicad_pcb", w / "imp.kicad_pcb"
bd = F.drc(base)
bk, bopen = F.vkeys(bd), R3.open_by_net(bd)
bb = pcbnew.LoadBoard(str(base))
zn = {z.GetNetname() for z in bb.Zones() if not z.GetIsRuleArea()}
win = wins[wi]
wb = R3.shrink_box(bb, win)
tmp = w / "tmp_cut.kicad_pcb"
routed = R3.cut(base, tmp, wb)["nets"] - zn
mm = pcbnew.FromMM
tm = pcbnew.ToMM


def finish(out, arm, extra):
    F._sidecars(lifted, out)
    F.refill(out)
    dd = F.drc(out)
    op = R3.open_by_net(dd)
    nd = F.vdelta(F.vkeys(dd), bk)
    row = {"wi": wi, "arm": arm, "kicad_unrouted": sum(op.values()), "base_open": sum(bopen.values()),
           "dangling": nd.pop("track_dangling|Track", 0), "new_drc": nd}
    row.update(extra)
    sdd, sb = S.Side(d, clear), S.Side(W.A.parse_board(base), clear)
    o0, s0 = R3.sec(sdd, sb, bundles, win, row["base_open"])
    o1, s1 = R3.sec(sdd, S.Side(W.A.parse_board(out), clear), bundles, win, row["kicad_unrouted"])
    row["score"] = [s0, s1]
    json.dump(row, open(w / ("arm%s.json" % arm), "w"))
    print(json.dumps(row))


# arm C
c = w / "outC.kicad_pcb"
shutil.copyfile(imp, c)
finish(c, "C", {})

# arm B
lb, ib = W.load(lifted), W.load(imp)


def inb(x, y):
    return wb[0] < x < wb[2] and wb[1] < y < wb[3]


ends = []
have = set()
for t in lb.GetTracks():
    if t.GetClass() == "PCB_TRACK":
        have.add((t.GetNetname(), t.GetLayer(), t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y))
        if t.GetNetname() in routed:
            for p in (t.GetStart(), t.GetEnd()):
                ends.append((t.GetNetname(), t.GetLayer(), tm(p.x), tm(p.y)))
nk = nj = 0
cutpts = []
for t in ib.GetTracks():
    nn = t.GetNetname()
    net = lb.FindNet(nn)
    if nn not in routed or net is None:
        continue
    if t.GetClass() == "PCB_VIA":
        p = t.GetPosition()
        if inb(tm(p.x), tm(p.y)):
            v = pcbnew.PCB_VIA(lb)
            v.SetPosition(p)
            v.SetViaType(t.GetViaType())
            v.SetLayerPair(t.TopLayer(), t.BottomLayer())
            v.SetWidth(t.GetWidth())
            v.SetDrill(t.GetDrill())
            v.SetNet(net)
            lb.Add(v)
            nk += 1
    elif t.GetClass() == "PCB_TRACK":
        s, e = t.GetStart(), t.GetEnd()
        if (nn, t.GetLayer(), s.x, s.y, e.x, e.y) in have:
            continue
        sg = (tm(s.x), tm(s.y), tm(e.x), tm(e.y), 0, 0)
        c_ = S.clip(sg, *wb)
        if c_ is None or math.hypot(c_[2] - c_[0], c_[3] - c_[1]) < 1e-4:
            continue
        v = pcbnew.PCB_TRACK(lb)
        v.SetStart(pcbnew.VECTOR2I(mm(c_[0]), mm(c_[1])))
        v.SetEnd(pcbnew.VECTOR2I(mm(c_[2]), mm(c_[3])))
        v.SetLayer(t.GetLayer())
        v.SetWidth(t.GetWidth())
        v.SetNet(net)
        lb.Add(v)
        nk += 1
        for (px, py), (qx, qy) in (((c_[0], c_[1]), (sg[0], sg[1])), ((c_[2], c_[3]), (sg[2], sg[3]))):
            if math.hypot(px - qx, py - qy) > 1e-3:
                cutpts.append((nn, t.GetLayer(), px, py, t.GetWidth(), net))
for nn, lay, px, py, wd, net in cutpts:
    best = min(((math.hypot(px - x, py - y), x, y) for n2, l2, x, y in ends if n2 == nn and l2 == lay), default=None)
    if best and 1e-3 < best[0] <= 3.0:
        v = pcbnew.PCB_TRACK(lb)
        v.SetStart(pcbnew.VECTOR2I(mm(px), mm(py)))
        v.SetEnd(pcbnew.VECTOR2I(mm(best[1]), mm(best[2])))
        v.SetLayer(lay)
        v.SetWidth(wd)
        v.SetNet(net)
        lb.Add(v)
        nj += 1
out = w / "outB.kicad_pcb"
pcbnew.SaveBoard(str(out), lb)
finish(out, "B", {"kept": nk, "cut_ends": len(cutpts), "joined": nj})
