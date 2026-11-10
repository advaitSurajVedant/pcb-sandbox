"""E498 s2: build the seed plans for arms D (designer pattern) and R (our rule) for the 60 capacitor-row links, check
them against the v65 input board's pads (geometry), write seeded boards and plan json. Run: /usr/bin/python3 scripts/e498_mkplan.py
Writes runs/builder/e498/plan/{D,R}.json and {D,R}_seed.kicad_pcb, plan/geom.json."""
import json, math, pcbnew
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "runs/eval/fr-keepout@v65-e14-c3/dev-v2-rs2/pcbench__kitspace_120-channel-test-board/s0"
OUT = ROOT / "runs/builder/e498/plan"
VD, VDR, W, CLR = 0.762, 0.4, 0.178, 0.1778   # CLR: the board's rule
LANE = 0.7
mm = pcbnew.ToMM
B = json.load(open(ROOT / "runs/builder/e498/s1.json"))["B"]
brd = pcbnew.LoadBoard(str(SRC / "input.kicad_pcb"))
pads = []
for p in brd.GetPads():
    sz = p.GetSize(pcbnew.F_Cu)
    pads.append((p.GetNetname(), mm(p.GetPosition().x), mm(p.GetPosition().y), max(mm(sz.x), mm(sz.y)) / 2, p.IsOnLayer(pcbnew.B_Cu), p.GetAttribute() != pcbnew.PAD_ATTRIB_SMD))


def sd(p, a, c):
    dx, dy = c[0] - a[0], c[1] - a[1]
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def via_gap(net, x, y):
    return min([math.hypot(px - x, py - y) - r - VD / 2 - CLR for n, px, py, r, onb, thru in pads if n != net] + [9])


def line_gap(net, a, c, layer):
    g = 9
    for n, px, py, r, onb, thru in pads:
        if n == net or (layer == "B.Cu" and not onb):
            continue
        g = min(g, sd((px, py), a, c) - r - W / 2 - CLR)
    return g


def plan_D():
    """Designer's real copper (raw board) for the 60 nets: every track segment and via, his layer and spot."""
    d = pcbnew.LoadBoard(str(ROOT / "runs/fixtures/kitspace_120-channel-test-board/raw.kicad_pcb"))
    nets = {r["net"] for r in B}
    # input net of each link = net of the input pad at the link's pad spots (names may differ between raw and input)
    nmap, bad = {}, 0
    for r in B:
        cand = {n for n, px, py, rr, onb, thru in pads for q in r["pads"] if abs(px - q[0]) < 0.02 and abs(py - q[1]) < 0.02 and n.startswith("Net-")}
        if len(cand) == 1:
            nmap[r["net"]] = cand.pop()
        else:
            bad += 1
    print("net map", len(nmap), "unmapped", bad, "renamed", sum(1 for k, v in nmap.items() if k != v))
    segs, vias = [], []
    for t in d.GetTracks():
        n = t.GetNetname()
        if n not in nets or n not in nmap:
            continue
        n = nmap[n]
        if t.GetClass() == "PCB_VIA":
            vias.append(dict(net=n, x=round(mm(t.GetPosition().x), 3), y=round(mm(t.GetPosition().y), 3), dia=round(mm(t.GetWidth()), 3), drill=round(mm(t.GetDrillValue()), 3), type="protect"))
        elif t.GetClass() == "PCB_TRACK":
            segs.append(dict(net=n, layer="B.Cu" if t.GetLayer() == pcbnew.B_Cu else "F.Cu", w=round(mm(t.GetWidth()), 3), a=[mm(t.GetStart().x), mm(t.GetStart().y)], b=[mm(t.GetEnd().x), mm(t.GetEnd().y)], type="protect"))
        else:
            print("skipped", t.GetClass(), n)
    return segs, vias


def plan_R():
    """All 60 links on B.Cu, a via at each end. Links of a row whose spans overlap get lanes 0, +0.6, -0.6 mm (start order);
    lane 0: via in the pad when it fits (else 0.6 beside); lanes +-0.6: via beside the pad with an F.Cu stub."""
    segs, vias, moved = [], [], 0
    rows = {}
    for r in B:
        rows.setdefault(round(r["pads"][0][1], 2), []).append(r)
    for y, lst in rows.items():
        lst.sort(key=lambda r: min(r["pads"][0][0], r["pads"][1][0]))
        cl = []
        for r in lst:
            lo, hi = sorted((r["pads"][0][0], r["pads"][1][0]))
            if cl and lo < cl[-1][0]:
                cl[-1][0] = max(cl[-1][0], hi); cl[-1][1].append(r)
            else:
                cl.append([hi, [r]])
        for _, members in cl:
            for k, r in enumerate(members):
                lane = (0, LANE, -LANE)[k % 3]
                n, pa = r["net"], r["pads"]
                pts = []
                for i in (0, 1):
                    x, yy = pa[i]
                    if lane == 0 and via_gap(n, x, yy) >= 0:
                        pts.append((x, yy, False))
                    else:
                        if lane == 0:
                            moved += 1
                        pts.append((x, yy + (lane or LANE), True))
                for x, yy, off in pts:
                    vias.append(dict(net=n, x=round(x, 3), y=round(yy, 3), dia=VD, drill=VDR, type="protect"))
                segs.append(dict(net=n, layer="B.Cu", w=W, a=[pts[0][0], pts[0][1]], b=[pts[1][0], pts[1][1]], type="protect"))
                for i in (0, 1):
                    if pts[i][2]:
                        segs.append(dict(net=n, layer="F.Cu", w=W, a=list(pa[i]), b=[pts[i][0], pts[i][1]], type="protect"))
    return segs, vias, moved


def seed_board(name, segs, vias):
    b = pcbnew.LoadBoard(str(SRC / "input.kicad_pcb"))
    for s in segs:
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(s["a"][0]), pcbnew.FromMM(s["a"][1])))
        t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(s["b"][0]), pcbnew.FromMM(s["b"][1])))
        t.SetWidth(pcbnew.FromMM(s["w"])); t.SetLayer(pcbnew.B_Cu if s["layer"] == "B.Cu" else pcbnew.F_Cu)
        t.SetNet(b.FindNet(s["net"])); b.Add(t)
    for v in vias:
        t = pcbnew.PCB_VIA(b)
        t.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(v["x"]), pcbnew.FromMM(v["y"])))
        t.SetWidth(pcbnew.FromMM(v['dia'])); t.SetDrill(pcbnew.FromMM(v['drill'])); t.SetNet(b.FindNet(v["net"])); b.Add(t)
    pcbnew.SaveBoard(str(OUT / (name + "_seed.kicad_pcb")), b)


def geom(segs, vias):
    """worst gap (mm, negative = clash) of seed vias / lines against foreign pads, and of different-net seed copper to each other."""
    g = dict(via_pad=min(via_gap(v["net"], v["x"], v["y"]) for v in vias),
             line_pad=min(line_gap(s["net"], s["a"], s["b"], s["layer"]) for s in segs))
    vv = 9
    for i, a in enumerate(vias):
        for c in vias[i + 1:]:
            if a["net"] != c["net"]:
                vv = min(vv, math.hypot(a["x"] - c["x"], a["y"] - c["y"]) - VD - CLR)
    vl = 9
    for s in segs:
        for v in vias:
            if v["net"] != s["net"]:
                vl = min(vl, sd((v["x"], v["y"]), s["a"], s["b"]) - VD / 2 - W / 2 - CLR)
    ll = 9
    for i, s in enumerate(segs):
        for t in segs[i + 1:]:
            if s["net"] != t["net"] and s["layer"] == t["layer"]:
                for p, q in ((s, t), (t, s)):
                    for e in (q["a"], q["b"]):
                        ll = min(ll, sd(e, p["a"], p["b"]) - W - CLR)
    g.update(via_via=vv, via_line=vl, line_line_endpoints=ll)
    return {k: round(v, 3) for k, v in g.items()}


res = {}
for name, (segs, vias, *x) in (("D", (*plan_D(), 0)), ("R", plan_R())):
    json.dump(dict(stats={}, segments=segs, vias=vias, board_key="e498" + name, board="120-channel"), open(OUT / (name + ".json"), "w"))
    seed_board(name, segs, vias)
    res[name] = dict(wires=len(segs), vias=len(vias), via_spots_moved_beside=x[0], **geom(segs, vias))
json.dump(res, open(OUT / "geom.json", "w"), indent=1)
print(json.dumps(res))
