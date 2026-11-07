"""E406 s1: E405 run with a settable FR cap; also FR seconds to its last improvement.
usage: e406_run.py <short> <wi> <fr_cap_s>  -> runs/builder/e406/<short>/w<wi>_t<cap>/row.json"""
import datetime as dt
import json, re, shutil, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import window_clip as W  # noqa: E402
import section_route3 as R3  # noqa: E402
import section_score as S  # noqa: E402
from router.bundle_finish import finish as F  # noqa: E402
from router.fr_keepout import keepout  # noqa: E402
from eval import kicad_py  # noqa: E402
import pcbnew  # noqa: E402

short, wi, cap = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
name, rd, d, bundles, clear, wins = R3.prep(short)
w = R3.ROOT / "runs/builder/e406" / short / ("w%d_t%d" % (wi, cap))
w.mkdir(parents=True, exist_ok=True)
src = R3.ROOT / "runs/builder/e402" / short / "r1" / "board.kicad_pcb"
base = w / "base.kicad_pcb"
shutil.copyfile(src, base); F._sidecars(src, base); F.refill(base)
bd = F.drc(base)
bk, bopen = F.vkeys(bd), R3.open_by_net(bd)
bb = pcbnew.LoadBoard(str(base))
zn = {z.GetNetname() for z in bb.Zones() if not z.GetIsRuleArea()}
win = wins[wi]
wb = R3.shrink_box(bb, win)
t0 = time.time()
lifted = w / "lifted.kicad_pcb"
nets = R3.cut(base, lifted, wb)["nets"]
F._sidecars(base, lifted)
routed = nets - zn
row = {"board": short, "win": win, "cap": cap, "box": [round(v, 1) for v in wb], "nets": len(nets), "base_open": sum(bopen.values())}
dsn, minima = W.clip_dsn(lifted, w, routed)
ses, cnt = W.fr(dsn, w, cap)
log = (w / "fr.log").read_text()
m = re.search(r"started with (\d+) unrouted", log)
row["fr_start"] = int(m.group(1)) if m else None
m2 = re.search(r"final score: [\d.]+ \((\d+) unrouted", log)
row["fr_end"] = int(m2.group(1)) if m2 else cnt
ev = []
for ln_ in log.splitlines():
    mm = re.search(r"^(\S+ \S+) .*pass #(\d+) .*\((\d+) unrouted", ln_)
    if mm:
        ev.append((dt.datetime.strptime(mm.group(1), "%Y-%m-%d %H:%M:%S.%f"), int(mm.group(3))))
if ev:
    t_first = dt.datetime.strptime(re.search(r"^(\S+ \S+)", log).group(1), "%Y-%m-%d %H:%M:%S.%f")
    best = min(c for _, c in ev)
    row["fr_last_improve_s"] = round((next(t for t, c in ev if c == best) - t_first).total_seconds(), 1)
    row["fr_passes"] = len(ev)
if not (ses and ses.exists() and ses.stat().st_size):
    row["error"] = "no session"; print(json.dumps(row)); json.dump(row, open(w / "row.json", "w")); sys.exit()
txt, _ = keepout.clamp_ses(ses.read_text(), minima["min_track_width"])
txt, _ = keepout.widen_ses_to_class(txt, dsn.read_text())
ses.write_text(txt)
imp = w / "imp.kicad_pcb"
kicad_py.run("import-ses", lifted, ses, imp)
F._sidecars(lifted, imp)
lb, ib = W.load(lifted), W.load(imp)


def mid(t):
    a, c = t.GetStart(), t.GetEnd()
    return pcbnew.ToMM((a.x + c.x) // 2), pcbnew.ToMM((a.y + c.y) // 2)


def ln(b):
    r = {}
    for t in b.GetTracks():
        if t.GetClass() == "PCB_TRACK":
            r[t.GetNetname()] = r.get(t.GetNetname(), 0) + pcbnew.ToMM(t.GetLength())
    return r


l0, l1 = ln(lb), ln(ib)
drop = sum(1 for n, v in l1.items() if n not in routed and v - l0.get(n, 0) > 0.05)
kept = 0
for t in ib.GetTracks():
    nn = t.GetNetname()
    net = lb.FindNet(nn)
    if nn not in routed or net is None:
        continue
    if t.GetClass() == "PCB_VIA":
        p = t.GetPosition(); x, y = pcbnew.ToMM(p.x), pcbnew.ToMM(p.y)
        if not (wb[0] + 0.01 < x < wb[2] - 0.01 and wb[1] + 0.01 < y < wb[3] - 0.01):
            continue
        v = pcbnew.PCB_VIA(lb); v.SetPosition(p); v.SetViaType(t.GetViaType()); v.SetLayerPair(t.TopLayer(), t.BottomLayer())
        v.SetWidth(t.GetWidth()); v.SetDrill(t.GetDrill()); v.SetNet(net); lb.Add(v); kept += 1
    elif t.GetClass() == "PCB_TRACK":
        x, y = mid(t)
        if not (wb[0] + 0.01 < x < wb[2] - 0.01 and wb[1] + 0.01 < y < wb[3] - 0.01):
            continue
        v = pcbnew.PCB_TRACK(lb); v.SetStart(t.GetStart()); v.SetEnd(t.GetEnd()); v.SetLayer(t.GetLayer()); v.SetWidth(t.GetWidth()); v.SetNet(net)
        lb.Add(v); kept += 1
ib = lb
out = w / "out.kicad_pcb"
pcbnew.SaveBoard(str(out), ib); F._sidecars(lifted, out)
F.refill(out)
dd = F.drc(out)
op = R3.open_by_net(dd)
row["kept_new"], row["dropped_nonlifted"] = kept, drop
row["kicad_unrouted"] = sum(op.values())
nd = F.vdelta(F.vkeys(dd), bk)
row["dangling"] = nd.pop("track_dangling|Track", 0)
row["new_drc"] = nd
sdd, sb = S.Side(d, clear), S.Side(W.A.parse_board(base), clear)
o0, s0 = R3.sec(sdd, sb, bundles, win, sum(bopen.values()))
o1, s1 = R3.sec(sdd, S.Side(W.A.parse_board(out), clear), bundles, win, row["kicad_unrouted"])
row.update(vias=[o0["vias"], o1["vias"]], score=[s0, s1], secs=round(time.time() - t0))
row["whole"] = row["kicad_unrouted"] <= row["base_open"] and not nd
json.dump(row, open(w / "row.json", "w")); print(json.dumps(row))
