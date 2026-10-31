"""E271 B: write exit stubs for each bundle end into alone_in -> alone_stub_in.kicad_pcb (unfixed tracks). Informational.
usage: uv run python scripts/e271_stubs.py <board-prefix>   (needs runs/builder/e270/<full>/s0/alone_in.kicad_pcb)"""
import json, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import e266_split as S
import pcbnew
ap, ROOT = S.ap, S.ROOT
mm = pcbnew.FromMM
tomm = pcbnew.ToMM
pre = sys.argv[1]
full = next(p.name for p in (ROOT / "runs/builder/e270").iterdir() if pre in p.name)
d = ROOT / "runs/builder/e270" / full / "s0"
bi = ap.parse_board(d / "input.kicad_pcb")
bundles = ap.find_bundles(bi, str(d / "input.kicad_pcb"), ap.ratsnest(bi, max_pads=5000))
board = pcbnew.LoadBoard(str(d / "alone_in.kicad_pcb"))
pads = list(board.GetPads())


def pad_at(x, y):
    best = None
    for p in pads:
        q = p.GetPosition()
        dd = math.hypot(tomm(q.x) - x, tomm(q.y) - y)
        if dd < 0.3 and p.GetNetCode() != 0 and (best is None or dd < best[0]):
            best = (dd, p)
    return best[1] if best else None


def rect_dist(p, x, y):
    b = p.GetBoundingBox()
    x0, y0, x1, y1 = tomm(b.GetLeft()), tomm(b.GetTop()), tomm(b.GetRight()), tomm(b.GetBottom())
    return math.hypot(max(x0 - x, 0, x - x1), max(y0 - y, 0, y - y1))


cands = []
stats = dict(bundles=len(bundles), ends=0)
for bd in bundles:
    for end, other in (("ends_a", "ends_b"), ("ends_b", "ends_a")):
        E, O = bd[end], bd[other]
        ps = [p for p in (pad_at(*e) for e in E) if p]
        if len(ps) < 3:
            continue
        stats["ends"] += 1
        cx, cy = sum(e[0] for e in E) / len(E), sum(e[1] for e in E) / len(E)
        ox, oy = sum(e[0] for e in O) / len(O), sum(e[1] for e in O) / len(O)
        ux, uy = ap._axis(E)
        nx, ny = -uy, ux
        if (ox - cx) * nx + (oy - cy) * ny < 0:
            nx, ny = -nx, -ny
        fb = ps[0].GetParentFootprint().GetBoundingBox(False)
        pitch = bd["pitch_a"] if end == "ends_a" else bd["pitch_b"]
        x0, y0, x1, y1 = tomm(fb.GetLeft()), tomm(fb.GetTop()), tomm(fb.GetRight()), tomm(fb.GetBottom())
        for p in ps:
            q = p.GetPosition()
            x, y = tomm(q.x), tomm(q.y)
            ts = []
            if abs(nx) > 1e-6:
                ts.append((x1 - x) / nx if nx > 0 else (x0 - x) / nx)
            if abs(ny) > 1e-6:
                ts.append((y1 - y) / ny if ny > 0 else (y0 - y) / ny)
            pos = [t for t in ts if t > 0]
            L = min((min(pos) if pos else 0) + 1.0, 6.0)
            nc = board.GetDesignSettings().m_NetSettings.GetEffectiveNetClass(p.GetNetname())
            w = tomm(nc.GetTrackWidth()) if nc else 0.25
            clr = tomm(nc.GetClearance()) if nc else 0.2
            if pitch:
                w = max(0.1, min(w, pitch - clr - 0.02))
            lay = pcbnew.F_Cu if p.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu
            cands.append(dict(pad=p, x=x, y=y, ex=x + nx * L, ey=y + ny * L, w=w, clr=clr, lay=lay, L=L))


def seg_pt(ax, ay, bx, by, px, py):
    dx, dy = bx - ax, by - ay
    t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / max(dx * dx + dy * dy, 1e-12)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def bad(c, others):
    n = max(2, int(c["L"] / 0.05))
    pts = [(c["x"] + (c["ex"] - c["x"]) * q / n, c["y"] + (c["ey"] - c["y"]) * q / n) for q in range(n + 1)]
    nc = c["pad"].GetNetCode()
    for p in pads:
        if p.GetNetCode() == nc and p.GetNetCode() != 0 or not p.IsOnLayer(c["lay"]):
            continue
        for x, y in pts[1:]:
            if rect_dist(p, x, y) < c["w"] / 2 + c["clr"] - 1e-6:
                return True
    for o in others:
        if o is c or o["lay"] != c["lay"] or o["pad"].GetNetCode() == nc:
            continue
        for x, y in pts[::2]:
            if seg_pt(o["x"], o["y"], o["ex"], o["ey"], x, y) < (c["w"] + o["w"]) / 2 + max(c["clr"], o["clr"]) - 1e-6:
                return True
    return False


keep = [c for c in cands if not bad(c, cands)]
keep = [c for c in keep if not bad(c, keep)]
for c in keep:
    t = pcbnew.PCB_TRACK(board)
    t.SetStart(pcbnew.VECTOR2I(mm(c["x"]), mm(c["y"])))
    t.SetEnd(pcbnew.VECTOR2I(mm(c["ex"]), mm(c["ey"])))
    t.SetWidth(mm(c["w"]))
    t.SetLayer(c["lay"])
    t.SetNet(c["pad"].GetNet())
    board.Add(t)
board.Save(str(d / "alone_stub_in.kicad_pcb"))
stats.update(cands=len(cands), stubs=len(keep), dropped=len(cands) - len(keep), stub_mm=round(sum(c["L"] for c in keep), 1), board=full)
print(json.dumps(stats))
