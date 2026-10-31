"""E274 (router/fr_keepout/ribbon.py): lay each unequal-pitch bundle as one straight ribbon at the narrow pitch.
    /usr/bin/python3 -m router.fr_keepout.ribbon_lay <input.kicad_pcb> <out.kicad_pcb>   -> one JSON line
Bundles come from pads and ratsnest only (tools/autopsy.py find_bundles). A bundle is class b when its pin rows differ in
pitch by RATIO or more. Wires start at the narrow row's pads, run along the line to the wide row and stop where a 45-degree
fan to the wide row's span would begin (fan = (wide span - narrow span)/2). Shifted sideways up to one span if blocked."""
import importlib.util, json, math, sys
from pathlib import Path
import pcbnew

ROOT = Path(__file__).resolve().parents[2]
RATIO = 1.5
spec = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
ap = importlib.util.module_from_spec(spec); sys.modules["autopsy"] = ap; spec.loader.exec_module(ap)
mm, tomm = pcbnew.FromMM, pcbnew.ToMM
src, dst = sys.argv[1], sys.argv[2]
FORCED = len(sys.argv) > 3 and sys.argv[3] == "forced"  # E276: legal exit pitch, staggered ends, stand-in pad list
EXIT_L = 2.0
board = pcbnew.LoadBoard(src)
pads = list(board.GetPads())
bi = ap.parse_board(Path(src))
bundles = ap.find_bundles(bi, src, ap.ratsnest(bi, max_pads=5000))
ns = board.GetDesignSettings().m_NetSettings


def pad_at(x, y):
    best = None
    for p in pads:
        q = p.GetPosition()
        d = math.hypot(tomm(q.x) - x, tomm(q.y) - y)
        if d < 0.3 and p.GetNetCode() != 0 and (best is None or d < best[0]):
            best = (d, p)
    return best[1] if best else None


def rect_dist(p, x, y):
    b = p.GetBoundingBox()
    x0, y0, x1, y1 = tomm(b.GetLeft()), tomm(b.GetTop()), tomm(b.GetRight()), tomm(b.GetBottom())
    return math.hypot(max(x0 - x, 0, x - x1), max(y0 - y, 0, y - y1))


def tr_dist(t, x, y):
    a, b = t.GetStart(), t.GetEnd()
    ax, ay, bx, by = tomm(a.x), tomm(a.y), tomm(b.x), tomm(b.y)
    dx, dy = bx - ax, by - ay
    u = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / max(dx * dx + dy * dy, 1e-12)))
    return math.hypot(x - ax - u * dx, y - ay - u * dy) - tomm(t.GetWidth()) / 2


DBG = []


def blocked(wire, layer, tracks_now):
    (x0, y0, x1, y1, w, clr, net) = wire
    L = math.hypot(x1 - x0, y1 - y0)
    n = max(2, int(L / 0.1))
    for q in range(1, n + 1):
        x, y = x0 + (x1 - x0) * q / n, y0 + (y1 - y0) * q / n
        for p in pads:
            if p.GetNetCode() == net or not p.IsOnLayer(layer):
                continue
            if rect_dist(p, x, y) < w / 2 + clr - 1e-6:
                DBG.append(("pad", round(q / n, 2), round(L, 1), p.GetParentFootprint().GetReference() + "-" + p.GetNumber(), p.GetNetname(), round(rect_dist(p, x, y), 3), round(w, 3), round(clr, 3)))
                return True
        for t in tracks_now:
            if t.GetNetCode() == net or t.GetLayer() != layer or t.Type() == pcbnew.PCB_VIA_T:
                continue
            if tr_dist(t, x, y) < w / 2 + clr - 1e-6:
                DBG.append(("trk", round(q / n, 2), round(L, 1)))
                return True
    return False


stats = dict(bundles=len(bundles), class_b=0, laid=0, dropped=0, wires=0, ribbon_mm=0.0, why={})
new = []


def drop(why):
    stats["dropped"] += 1
    stats["why"][why] = stats["why"].get(why, 0) + 1


for bd in bundles:
    pa, pb = bd["pitch_a"], bd["pitch_b"]
    if max(pa, pb) / max(min(pa, pb), 1e-6) < RATIO:
        continue
    stats["class_b"] += 1
    if bd["order"] not in ("same", "mirrored"):
        drop("mixed_order")
        continue
    na, nb = (bd["ends_a"], bd["ends_b"]) if pa <= pb else (bd["ends_b"], bd["ends_a"])  # n = narrow row
    P = [pad_at(*e) for e in na]
    Q = [pad_at(*e) for e in nb]
    if any(p is None for p in P) or any(q is None for q in Q):
        drop("no_pad")
        continue
    cx, cy = sum(e[0] for e in na) / len(na), sum(e[1] for e in na) / len(na)
    wx, wy = sum(e[0] for e in nb) / len(nb), sum(e[1] for e in nb) / len(nb)
    D = math.hypot(wx - cx, wy - cy)
    # E274 s2: the ribbon points straight from the narrow row's centre at the wide row's centre (s1 left along the narrow row's
    # normal, so Freerouting still fanned each wire across the run); the fan stretch is the last (wide span - narrow span)/2
    D = math.hypot(wx - cx, wy - cy)
    if D < 1e-6:
        drop("run_short")
        continue
    ux, uy = (wx - cx) / D, (wy - cy) / D
    if D < 3.0:
        drop("run_short")
        continue
    vx, vy = -uy, ux
    off = [(e[0] - cx) * vx + (e[1] - cy) * vy for e in na]       # sideways position of each narrow pad
    offw = [(e[0] - wx) * vx + (e[1] - wy) * vy for e in nb]
    span_n, span_w = max(off) - min(off), max(offw) - min(offw)
    fan = max(0.0, (span_w - span_n) / 2)
    run = D - fan
    if run < 3.0:
        drop("run_short")
        continue
    srt = sorted(off)
    gap = min(b - a for a, b in zip(srt, srt[1:])) if len(srt) > 1 else 0
    if gap <= 1e-3:
        drop("row_along_run")
        continue
    nets = [p.GetNetname() for p in P]
    wires0, ok = [], True
    for p, o in zip(P, off):
        nc = ns.GetEffectiveNetClass(p.GetNetname())
        w = tomm(nc.GetTrackWidth()) if nc else 0.25
        clr = tomm(nc.GetClearance()) if nc else 0.2
        if not FORCED:
            w = min(w, gap - clr - 0.02)
        if w < 0.1:
            ok = False
            break
        lay = pcbnew.F_Cu if p.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu
        q = p.GetPosition()
        x, y = tomm(q.x), tomm(q.y)
        wires0.append((x, y, w, clr, p.GetNetCode(), lay, p.GetNet()))
    if not ok:
        drop("pitch_too_tight")
        continue
    if FORCED:
        wmax = max(w_[2] for w_ in wires0)
        pe = max(gap, wmax + max(w_[3] for w_ in wires0) + 0.02)    # exit pitch: legal wire + clearance
        sc = pe / gap
        eoff = [o * sc for o in off]
        fanf = max(0.0, (span_w - (max(eoff) - min(eoff))) / 2)
        # stagger: on each side of the centre the outermost wire ends first, each next one a pitch further
        order = {}
        for sgn in (1, -1):
            side = sorted([i for i, o in enumerate(eoff) if (o >= 0) == (sgn > 0)], key=lambda i: -abs(eoff[i]))
            for r, i in enumerate(side):
                order[i] = r
        extra = max(order.values()) * pe
        run0 = D - fanf - extra
        if run0 < EXIT_L + 1.0:
            run0 = D - extra - 0.5
        if run0 < EXIT_L + 1.0:
            drop("run_short")
            continue
        tracks_now = list(board.GetTracks()) + [t for t, _ in new]
        placed = None
        for ws, fr, k in [(ws_, fr_, k_) for ws_ in (1.0, 0.8, 0.6) for fr_ in (1.0, 0.8, 0.6, 0.4) for k_ in [0] + [s_ * j for j in range(1, int(span_n / 0.1) + 1) for s_ in (1, -1)]]:
            cand, bad = [], False
            for i, (x, y, w0_, clr, nc_, lay, net) in enumerate(wires0):
                w = w0_ * ws
                if w < 0.12 or run0 * fr < EXIT_L + 1.0:
                    bad = True
                    break
                bb = P[i].GetBoundingBox()   # straight stub out of the pad first, the sideways spread starts beyond its end
                ext = max(abs((tomm(cx_) - x) * ux + (tomm(cy_) - y) * uy) for cx_ in (bb.GetLeft(), bb.GetRight()) for cy_ in (bb.GetTop(), bb.GetBottom()))
                sx_, sy_ = x + ux * (ext + 0.1), y + uy * (ext + 0.1)
                dv = eoff[i] - off[i] + k * 0.1
                ax, ay = sx_ + ux * EXIT_L + vx * dv, sy_ + uy * EXIT_L + vy * dv
                L = (run0 + order[i] * pe) * fr + ext
                bx, by = x + ux * L + vx * dv, y + uy * L + vy * dv
                segs = [(x, y, sx_, sy_, w, clr, nc_), (sx_, sy_, ax, ay, w, clr, nc_), (ax, ay, bx, by, w, clr, nc_)]
                if any(blocked(sg, lay, tracks_now) for sg in segs):
                    bad = True
                    break
                cand.append((segs, lay, net, (bx, by, w, i)))
            if not bad:
                placed = cand
                break
        if not placed:
            drop("blocked")
            stats.setdefault("dbg", []).append(DBG[-1:])
            continue
        for (segs, lay, net, (bx, by, w, i)) in placed:
            for wire in segs:
                t = pcbnew.PCB_TRACK(board)
                t.SetStart(pcbnew.VECTOR2I(mm(wire[0]), mm(wire[1])))
                t.SetEnd(pcbnew.VECTOR2I(mm(wire[2]), mm(wire[3])))
                t.SetWidth(mm(wire[4]))
                t.SetLayer(lay)
                t.SetNet(net)
                board.Add(t)
                new.append((t, net))
            fp = P[i].GetParentFootprint()
            stats.setdefault("standins", []).append(dict(net=P[i].GetNetname(), pin=fp.GetReference() + "-" + P[i].GetNumber(),
                                                         x=bx, y=by, w=w, layer="F.Cu" if lay == pcbnew.F_Cu else "B.Cu"))
        stats["laid"] += 1
        stats["wires"] += len(placed)
        stats["ribbon_mm"] += sum(run0 + order[i] * pe for i in range(len(placed)))
        stats.setdefault("nets", []).extend(nets)
        continue
    # lay at the narrow pitch: wires keep their sideways offsets (= the narrow row's own pitch)
    tracks_now = list(board.GetTracks()) + [t for t, _ in new]
    placed = None
    step = 0.1
    full = run
    for f, k in [(f, k) for f in (1.0, 0.85, 0.7, 0.55, 0.4) for k in [0] + [s * j for j in range(1, int(span_n / step) + 1) for s in (1, -1)]]:
        run = full * f
        if run < 3.0:
            continue
        cand = []
        bad = False
        for (x, y, w, clr, nc_, lay, net) in wires0:
            sx, sy = x + vx * k * step, y + vy * k * step
            wire = (sx, sy, sx + ux * run, sy + uy * run, w, clr, nc_)
            if blocked(wire, lay, tracks_now):
                bad = True
                break
            cand.append((wire, lay, net))
        if not bad:
            placed = cand
            break
    if not placed:
        drop("blocked")
        stats.setdefault("dbg", []).append(DBG[-1:])
        continue
    for (wire, lay, net) in placed:
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(pcbnew.VECTOR2I(mm(wire[0]), mm(wire[1])))
        t.SetEnd(pcbnew.VECTOR2I(mm(wire[2]), mm(wire[3])))
        t.SetWidth(mm(wire[4]))
        t.SetLayer(lay)
        t.SetNet(net)
        board.Add(t)
        new.append((t, net))
    stats["laid"] += 1
    stats["wires"] += len(placed)
    stats["ribbon_mm"] += run * len(placed)
    stats.setdefault("nets", []).extend(nets)
stats["ribbon_mm"] = round(stats["ribbon_mm"], 1)
pcbnew.SaveBoard(dst, board)
print(json.dumps(stats))
