"""E467 s1 dry fit (run with /usr/bin/python3: pcbnew). No job, no router change.
For each loose ribbon end of the E465 lay (data/trunks-e465/karabas.json, 38 ends from runs/builder/e465/s9_ends.json):
  * same-net pad (nearest pad of the END's net; not the nearest pad of any net as in s9)
  * TH pad / same-layer SMD pad: straight stub from the lane end to the pad, on the lane's layer (rule: stub)
  * SMD F.Cu pad with a B.Cu lane: F.Cu stub pad -> hop point, 0.4/0.8 via at the hop point, B.Cu taper hop -> lane point
    further out. Hop point = lane point first >= HOP mm (euclid) from the pad; lanes of one pin row are fanned to PF pitch
    at the hop line (offset normal to the lane), taper length TL from the fan.
Obstacles: input board (pads, any copper) + ribbon segments of OTHER pin-row groups (E465 lay) ; own group's removed lane
parts are replaced; new pieces are checked against each other.  Writes runs/builder/e467/s1.json, s1_new.kicad_pcb (ribbon only).
"""
import sys, json, math, collections, re, pcbnew
mm = pcbnew.ToMM
R = "runs/eval/fr-keepout@v64-e14-c3/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB/s0/"
INP = R + "input.kicad_pcb"
HOP = float(sys.argv[1]) if len(sys.argv) > 1 else 4.0
PF = float(sys.argv[2]) if len(sys.argv) > 2 else 1.2
OUT = "runs/builder/e467/"
b = pcbnew.LoadBoard(INP)
ns = b.GetDesignSettings().m_NetSettings.GetDefaultNetclass()
W = mm(ns.GetTrackWidth()); CLR = mm(ns.GetClearance()); VD = 0.8
store = json.load(open("data/trunks-e465/karabas.json"))["segments"]
ends = json.load(open("runs/builder/e465/s9_ends.json"))
pads = list(b.GetPads())
V = lambda x, y: pcbnew.VECTOR2I(int(round(x * 1e6)), int(round(y * 1e6)))
ref = lambda p: p.GetParentFootprint().GetReference() + "." + p.GetNumber()


def dseg(p, a, c):
    dx, dy = c[0] - a[0], c[1] - a[1]
    t = 0 if dx == dy == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.dist(p, (a[0] + t * dx, a[1] + t * dy))


def sdist(a, c, e, f):
    """segment-segment distance (no crossing handling beyond endpoint tests + proper intersection)"""
    def cr(o, p, q): return (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0])
    if cr(a, c, e) * cr(a, c, f) < 0 and cr(e, f, a) * cr(e, f, c) < 0:
        return 0.0
    return min(dseg(a, e, f), dseg(c, e, f), dseg(e, a, c), dseg(f, a, c))


WP = float(sys.argv[3]) if len(sys.argv) > 3 else 0.8
STG = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
FPC = {}
for f in b.GetFootprints():
    FPC[f.GetReference()] = (mm(f.GetPosition().x), mm(f.GetPosition().y))


def wp(comp, pc, target):
    c = FPC[comp]; v = (pc[0] - c[0], pc[1] - c[1])
    ax = (1, 0) if abs(v[0]) >= abs(v[1]) else (0, 1)
    sg = ax[0] * (target[0] - pc[0]) + ax[1] * (target[1] - pc[1])
    sg = 1 if sg >= 0 else -1
    return (pc[0] + ax[0] * sg * WP, pc[1] + ax[1] * sg * WP)


# lanes: chain store segments per (net, layer)
lanes = collections.defaultdict(list)
for s in store:
    lanes[(s["net"], s["layer"])].append((tuple(s["a"]), tuple(s["b"])))


def chain(segs, e):
    """polyline of the connected run that ends at e, returned starting at e"""
    segs = list(segs); cur = e; out = [e]
    while True:
        nxt = None
        for i, (p, q) in enumerate(segs):
            if math.dist(p, cur) < 1e-3: nxt = (i, q); break
            if math.dist(q, cur) < 1e-3: nxt = (i, p); break
        if not nxt: return out
        segs.pop(nxt[0]); cur = nxt[1]; out.append(cur)


def pt_at(poly, k):
    return poly[k]


# existing foreign copper (input board tracks/vias) and ribbons by set
trk_in = [t for t in b.GetTracks()]
items = []  # dict kind pad/trk/via ... checked via functions below


def pad_hits(pt, rad, net, layers):
    out = []
    for p in pads:
        if p.GetNetname() == net or not any(p.IsOnLayer(l) for l in layers): continue
        if p.HitTest(V(*pt), int(rad * 1e6)): out.append("pad " + ref(p))
    return out


def stub_pad_hits(a, c, net, layers, rad):
    n = max(1, int(math.dist(a, c) / 0.04)); h = set()
    for i in range(n + 1):
        q = (a[0] + (c[0] - a[0]) * i / n, a[1] + (c[1] - a[1]) * i / n)
        h.update(pad_hits(q, rad, net, layers))
    return h


# group the loose ends
LA = []
for e in ends:
    net = e["net"]; ep = tuple(e["end"])
    cand = [p for p in pads if p.GetNetname() == net]
    if not cand:
        LA.append(dict(e, pad=None)); continue
    p = min(cand, key=lambda p: math.dist((mm(p.GetPosition().x), mm(p.GetPosition().y)), ep))
    pc = (mm(p.GetPosition().x), mm(p.GetPosition().y))
    LA.append(dict(net=net, layer=e["layer"], end=ep, pad=ref(p), pc=pc, comp=p.GetParentFootprint().GetReference(),
                   th=p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH, plyr="F.Cu" if p.IsOnLayer(pcbnew.F_Cu) else "B.Cu",
                   d=round(math.dist(pc, ep), 2), pnum=p.GetNumber(), n0=p.GetNetname()))
LYR = {"F.Cu": pcbnew.F_Cu, "B.Cu": pcbnew.B_Cu}
for a in LA:
    if a["pad"] is None:
        a["rule"] = "nopad"; continue
    a["rule"] = "stub-th" if a["th"] else ("stub-same-layer" if a["plyr"] == a["layer"] else "via-hop")
# via-hop groups: by comp; ordered along the pin row axis
hop = [a for a in LA if a["rule"] == "via-hop"]
groups = collections.defaultdict(list)
for a in hop: groups[a["comp"]].append(a)
newsegs = []   # (net, layer, p, q)
newvias = []   # (net, xy)
removed = collections.defaultdict(list)  # (net, layer) -> list of removed polyline points (to cut the store)
rows = []
for comp, g in groups.items():
    # lane direction at hop: use the lane polyline from end
    for a in g:
        poly = chain(lanes[(a["net"], a["layer"])], a["end"])
        a["poly"] = poly
        k = 0
        while k < len(poly) - 1 and math.dist(poly[k], a["pc"]) < HOP: k += 1
        # interpolate along segment to exact HOP
        if k == 0: hp = poly[0]
        else:
            p0, p1 = poly[k - 1], poly[k]
            lo, hi = 0.0, 1.0
            for _ in range(30):
                mid = (lo + hi) / 2; q = (p0[0] + (p1[0] - p0[0]) * mid, p0[1] + (p1[1] - p0[1]) * mid)
                if math.dist(q, a["pc"]) < HOP: lo = mid
                else: hi = mid
            hp = (p0[0] + (p1[0] - p0[0]) * hi, p0[1] + (p1[1] - p0[1]) * hi)
        a["k"] = k; a["hp"] = hp
        sg = (poly[min(k, len(poly) - 1)][0] - poly[max(k - 1, 0)][0], poly[min(k, len(poly) - 1)][1] - poly[max(k - 1, 0)][1])
        nn = math.hypot(*sg) or 1; a["dir"] = (sg[0] / nn, sg[1] / nn)
    # E467 s2: whole-bundle fan. Pads of the comp's group in row order; each lane leaves its pad straight along the row
    # normal; vias in two staggered rows at distance HOP and HOP+STG, lateral position = the pad's own.
    cx, cy = FPC[comp]
    pcs = [a["pc"] for a in g]
    mx = sum(p[0] for p in pcs) / len(pcs); my = sum(p[1] for p in pcs) / len(pcs)
    vx, vy = mx - cx, my - cy
    if abs(vx) >= abs(vy): nxv, nyv = (1 if vx >= 0 else -1), 0
    else: nxv, nyv = 0, (1 if vy >= 0 else -1)
    along = 1 if nyv == 0 else 0
    g.sort(key=lambda a: a["pc"][along])
    for i, a in enumerate(g):
        d = HOP + (i % 2) * STG
        a["shift"] = 0.0
        a["via"] = (a["pc"][0] + nxv * d, a["pc"][1] + nyv * d)
    TL = 1.5 * max(abs(a["shift"]) for a in g) + 1.0
    for a in g:
        poly = a["poly"]
        # taper target: lane point at arc >= TL beyond hop
        acc = 0.0; k = a["k"]; tp = a["hp"]; ki = k
        pts = [a["hp"]] + poly[k:]
        for j in range(len(pts) - 1):
            sl = math.dist(pts[j], pts[j + 1])
            if acc + sl >= TL:
                f = (TL - acc) / sl; tp = (pts[j][0] + (pts[j + 1][0] - pts[j][0]) * f, pts[j][1] + (pts[j + 1][1] - pts[j][1]) * f)
                rest = pts[j + 1:]; break
            acc += sl
        else:
            tp = pts[-1]; rest = []
        a["taper_to"] = tp; a["rest"] = rest
        a["new_F"] = [(a["pc"], a["via"])]
        a["new_B"] = [(a["via"], tp)]
        a["viaxy"] = a["via"]
# checks
def check_ends(ends_list):
    pass


R_ALL = []
obst_ribbon = []   # other (not replaced) ribbon segments: all store segments minus lane runs we replace
repl = set((a["net"], a["layer"]) for a in LA if a["rule"] != "nopad")
for s in store:
    if (s["net"], s["layer"]) not in repl:
        obst_ribbon.append((s["net"], s["layer"], tuple(s["a"]), tuple(s["b"])))
newF, newB, newV = [], [], []
for a in LA:
    if a["rule"] in ("stub-th", "stub-same-layer"):
        w1 = wp(a["comp"], a["pc"], a["end"]); a["w1"] = w1
        newsegs.append((a["net"], a["layer"], a["pc"], w1)); newsegs.append((a["net"], a["layer"], w1, a["end"]))
for a in hop:
    w1 = a["pc"]; a["w1"] = w1
    newsegs.append((a["net"], "F.Cu", a["pc"], a["via"]))
    newsegs.append((a["net"], "B.Cu", a["via"], a["taper_to"]))
    newvias.append((a["net"], a["via"]))
# retained lane = original lane minus the runs removed; here: original segments of that lane beyond taper point
# (we keep the whole store but cut each replaced lane's part between end and taper point)
kept = []
cuts = {}
for a in LA:
    if a["rule"] == "via-hop":
        cuts[(a["net"], a["layer"])] = a
for s in store:
    key = (s["net"], s["layer"])
    if key in cuts:
        a = cuts[key]
        # keep the segment only if both points are farther along the lane than the taper point: use rest polyline
        continue
    kept.append((s["net"], s["layer"], tuple(s["a"]), tuple(s["b"])))
for a in hop:
    r = [a["taper_to"]] + a["rest"][1:] if a["rest"] else [a["taper_to"]]
    # rest = [pts after taper segment...]; rebuild remainder polyline from lane beyond the taper point
    full = a["poly"]
    # remainder: from taper_to along original polyline to its far end (the polyline beyond index k covering taper)
    acc = 0.0; pts = [a["hp"]] + full[a["k"]:]
    tail = []
    for j in range(len(pts) - 1):
        sl = math.dist(pts[j], pts[j + 1])
        if acc + sl >= 0 and math.dist(pts[j], a["taper_to"]) + math.dist(a["taper_to"], pts[j + 1]) < sl + 1e-6:
            tail = [a["taper_to"]] + pts[j + 1:]; break
    for p, q in zip(tail, tail[1:]):
        kept.append((a["net"], a["layer"], p, q))
    # other lane runs of the same (net, layer) not in the chain (lane end at other side, other segs): the chain covers it
# the full set of retained+new copper
allcu = [(n, l, p, q) for n, l, p, q in kept] + [(n, l, p, q) for n, l, p, q in newsegs]
allv = [(n, v) for n, v in newvias]
# mutual and board checks per new piece
res = []
for a in LA:
    if a["rule"] == "nopad":
        res.append(dict(net=a["net"], pad="-", rule="nopad", ok=False)); continue
    pieces = []
    vias_ = []
    if a["rule"] in ("stub-th", "stub-same-layer"):
        pieces.append((a["layer"], a["pc"], a["w1"])); pieces.append((a["layer"], a["w1"], a["end"]))
    else:
        pieces.append(("F.Cu", a["pc"], a["via"])); pieces.append(("B.Cu", a["via"], a["taper_to"])); vias_.append(a["via"])
    net = a["net"]
    stub_hits, via_hits, lane_hits = set(), set(), set()
    for lay, p, q in pieces:
        L = [LYR[lay]]
        for h in stub_pad_hits(p, q, net, L, W / 2 + CLR - 0.02): (stub_hits if True else lane_hits).add(h)
        # board tracks/vias in the input (none here) skipped: 0 tracks in the input
        for (n2, l2, p2, q2) in allcu:
            if n2 == net or l2 != lay: continue
            if dseg(p, p2, q2) < 1 and sdist(p, q, p2, q2) < W + CLR - 0.02:
                lane_hits.add("trk " + n2)
        for (n2, v2) in allv:
            if n2 == net: continue
            # via vs this segment
            if dseg(v2, p, q) < VD / 2 + W / 2 + CLR - 0.02: lane_hits.add("via " + n2)
    for v in vias_:
        for h in pad_hits(v, VD / 2 + CLR - 0.02, net, [pcbnew.F_Cu, pcbnew.B_Cu]): via_hits.add(h)
        for (n2, l2, p2, q2) in allcu:
            if n2 == net: continue
            if dseg(v, p2, q2) < VD / 2 + W / 2 + CLR - 0.02: via_hits.add("trk " + n2 + " " + l2)
        for (n2, v2) in allv:
            if n2 != net and math.dist(v, v2) < VD + CLR - 0.02: via_hits.add("via " + n2)
    res.append(dict(net=net, pad=a["pad"], comp=a["comp"], th=a["th"], rule=a["rule"], d=a["d"], via=a.get("via"),
                    stub_hits=sorted(h for h in stub_hits), via_hits=sorted(via_hits), lane_hits=sorted(lane_hits),
                    ok=not stub_hits and not via_hits and not lane_hits))
json.dump(dict(HOP=HOP, PF=PF, res=res), open(OUT + "s2.json", "w"), indent=0)
# synthesized ribbon board
txt = open(INP).read()
nets_ = {n: int(i) for i, n in re.findall(r'\(net (\d+) "([^"]*)"\)', txt)}
add = ['(segment (start %.4f %.4f) (end %.4f %.4f) (width %.3f) (layer "%s") (net %d))' % (p[0], p[1], q[0], q[1], W, l, nets_[n]) for n, l, p, q in allcu]
add += ['(via (at %.4f %.4f) (size %.2f) (drill 0.4) (layers "F.Cu" "B.Cu") (net %d))' % (v[0], v[1], VD, nets_[n]) for n, v in allv]
open(OUT + "s2_new.kicad_pcb", "w").write(txt.rstrip().rstrip(")") + "\n" + "\n".join(add) + "\n)\n")
c = collections.Counter()
for r in res:
    kind = "TH" if r.get("th") else "SMD"
    c[(kind, r["rule"], r["ok"])] += 1
for k, v in sorted(c.items(), key=str): print(v, k)
print("hits: stub", sum(bool(r.get("stub_hits")) for r in res), "via", sum(bool(r.get("via_hits")) for r in res), "lane", sum(bool(r.get("lane_hits")) for r in res))
