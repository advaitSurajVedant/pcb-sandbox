"""E468 s1 (/usr/bin/python3): designer's pad-to-first-via copper for the 38 karabas ends, fit onto E465 lay vs designer lanes.
Writes runs/builder/e468/s1.json. No router change."""
import json, math, collections, pcbnew
mm = pcbnew.ToMM
D = pcbnew.LoadBoard("runs/fixtures/karabas-nano_karabas-nano-revB/raw.kicad_pcb")
CLR = mm(D.GetDesignSettings().m_NetSettings.GetDefaultNetclass().GetClearance())
ends = json.load(open("runs/builder/e465/s9_ends.json"))
lay = json.load(open("data/trunks-e465/karabas.json"))["segments"]
PARTS = ("U2", "U1", "U6", "RN5", "J5", "J6")
CAP = 10.0
TOL = 0.002
P = lambda v: (mm(v.x), mm(v.y))


def dseg(p, a, c):
    dx, dy = c[0] - a[0], c[1] - a[1]
    t = 0 if dx == dy == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.dist(p, (a[0] + t * dx, a[1] + t * dy))


def sdist(a, c, e, f):
    def cr(o, p, q): return (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0])
    if cr(a, c, e) * cr(a, c, f) < 0 and cr(e, f, a) * cr(e, f, c) < 0: return 0.0
    return min(dseg(a, e, f), dseg(c, e, f), dseg(e, a, c), dseg(f, a, c))


LN = lambda t: D.GetLayerName(t.GetLayer())
trk = [(t.GetNetname(), LN(t), P(t.GetStart()), P(t.GetEnd()), mm(t.GetWidth())) for t in D.GetTracks() if t.GetClass() != "PCB_VIA"]
via = [(v.GetNetname(), P(v.GetPosition()), mm(v.GetWidth(pcbnew.F_Cu))) for v in D.GetTracks() if v.GetClass() == "PCB_VIA"]
pads = list(D.GetPads())


def copper(net, pad):
    pc = P(pad.GetPosition())
    lays = {D.GetLayerName(l) for l in pad.GetLayerSet().Seq()}
    segs = [s for s in trk if s[0] == net]
    pieces, vias, seen, fr = [], [], set(), []
    for i, s in enumerate(segs):
        if s[1] in lays and dseg(pc, s[2], s[3]) <= max(s[4] / 2, 0.15) + 0.01:
            fr.append(i); seen.add(i)
    while fr:
        i = fr.pop(); s = segs[i]
        if min(math.dist(pc, s[2]), math.dist(pc, s[3])) > CAP: continue
        pieces.append(s)
        for q in (s[2], s[3]):
            hv = [v for v in via if v[0] == net and math.dist(v[1], q) < 0.05]
            if hv:
                for v in hv:
                    if v not in vias: vias.append(v)
                continue
            for j, t in enumerate(segs):
                if j not in seen and t[1] == s[1] and (math.dist(t[2], q) < 0.01 or math.dist(t[3], q) < 0.01):
                    seen.add(j); fr.append(j)
    return pieces, vias


def fits(pieces, vias, net, obs_s, obs_v):
    hits = set()
    for (n, l, a, c, w) in pieces:
        for (n2, l2, e, f, w2) in obs_s:
            if n2 != net and l2 == l and sdist(a, c, e, f) - w / 2 - w2 / 2 < CLR - TOL: hits.add(n2)
        for (n2, p, d) in obs_v:
            if n2 != net and dseg(p, a, c) - w / 2 - d / 2 < CLR - TOL: hits.add(n2)
    for (n, p, d) in vias:
        for (n2, l2, e, f, w2) in obs_s:
            if n2 != net and dseg(p, e, f) - d / 2 - w2 / 2 < CLR - TOL: hits.add(n2)
        for (n2, p2, d2) in obs_v:
            if n2 != net and math.dist(p, p2) - d / 2 - d2 / 2 < CLR - TOL: hits.add(n2)
    return sorted(hits)


ours_s = [(s["net"], s["layer"], tuple(s["a"]), tuple(s["b"]), s["w"]) for s in lay]
rows = []
for e in ends:
    net = e["net"]
    cand = [p for p in pads if p.GetNetname() == net and p.GetParentFootprint().GetReference() in PARTS]
    ep = tuple(e["end"])
    if not cand:
        rows.append(dict(net=net, comp="?")); continue
    p = min(cand, key=lambda p: math.dist(P(p.GetPosition()), ep))
    comp = p.GetParentFootprint().GetReference()
    th = p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH
    pieces, vias = copper(net, p)
    ho = fits(pieces, vias, net, ours_s, [])
    hd = fits(pieces, vias, net, trk, via)
    xs = [q for s in pieces for q in (s[2], s[3])] + [v[1] for v in vias]
    rows.append(dict(net=net, comp=comp, pad=p.GetNumber(), th=th, n_seg=len(pieces), n_via=len(vias), on_ours=not ho, on_des=not hd,
                     hit_ours=ho, hit_des=hd, pc=P(p.GetPosition()), via_pos=[v[1] for v in vias], via_d=[v[2] for v in vias],
                     first=[(s[2], s[3], s[1]) for s in pieces][:2], comp_c=P(D.FindFootprintByReference(comp).GetPosition()),
                     bbox=[min(q[0] for q in xs), min(q[1] for q in xs), max(q[0] for q in xs), max(q[1] for q in xs)] if xs else None))
json.dump(rows, open("runs/builder/e468/s1.json", "w"))
t = collections.defaultdict(lambda: [0, 0, 0, collections.Counter()])
for r in rows:
    g = r["comp"] + ("(TH)" if r.get("th") else "(SMD)")
    x = t[g]; x[0] += 1; x[1] += bool(r.get("on_ours")); x[2] += bool(r.get("on_des"))
    for h in r.get("hit_ours", []): x[3][h] += 1
for g, x in sorted(t.items()): print(g, "ends", x[0], "on_ours", x[1], "on_des", x[2], "blk", dict(x[3].most_common(6)))
print("noseg", sum(1 for r in rows if r.get("n_seg", 1) == 0), "CLR", CLR)
