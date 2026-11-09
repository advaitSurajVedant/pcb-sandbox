"""E469 s1 (/usr/bin/python3, pcbnew): designer bus layers per escape zone + 'hop at zone edge' dry fit. Writes runs/builder/e469/s1*.json."""
import json, math, collections, pcbnew
mm = pcbnew.ToMM
D = pcbnew.LoadBoard("runs/fixtures/karabas-nano_karabas-nano-revB/raw.kicad_pcb")
CLR = 0.2; TOL = 0.002; VD = 0.8; M = 0.3
rows = json.load(open("runs/builder/e468/s1.json"))
ends = json.load(open("runs/builder/e465/s9_ends.json"))
lay = json.load(open("data/trunks-e465/karabas.json"))["segments"]
P = lambda v: (mm(v.x), mm(v.y))
LN = lambda t: D.GetLayerName(t.GetLayer())
trk = [(t.GetNetname(), LN(t), P(t.GetStart()), P(t.GetEnd()), mm(t.GetWidth())) for t in D.GetTracks() if t.GetClass() != "PCB_VIA"]
via = [(v.GetNetname(), P(v.GetPosition()), mm(v.GetWidth(pcbnew.F_Cu))) for v in D.GetTracks() if v.GetClass() == "PCB_VIA"]


def dseg(p, a, c):
    dx, dy = c[0] - a[0], c[1] - a[1]
    t = 0 if dx == dy == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.dist(p, (a[0] + t * dx, a[1] + t * dy))


def sdist(a, c, e, f):
    def cr(o, p, q): return (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0])
    if cr(a, c, e) * cr(a, c, f) < 0 and cr(e, f, a) * cr(e, f, c) < 0: return 0.0
    return min(dseg(a, e, f), dseg(c, e, f), dseg(e, a, c), dseg(f, a, c))


by = collections.defaultdict(list)
for r in rows: by[r["comp"]].append(r)
zone = {}
for c, L in by.items():
    bbs = [r["bbox"] for r in L if r.get("bbox")]
    zone[c] = [min(b[0] for b in bbs) - M, min(b[1] for b in bbs) - M, max(b[2] for b in bbs) + M, max(b[3] for b in bbs) + M]
padl = {c: L[0]["first"][0][2] for c, L in by.items()}
other = lambda l: "B.Cu" if l == "F.Cu" else "F.Cu"
nets = {c: {r["net"] for r in L} for c, L in by.items()}


def clip(a, b, z):
    t0, t1 = 0.0, 1.0
    for k in (0, 1):
        d = b[k] - a[k]
        for bound, sgn in ((z[k], 1), (z[k + 2], -1)):
            p = sgn * d; q = sgn * (a[k] - bound)
            if abs(p) < 1e-12:
                if q < 0: return None
            else:
                t = -q / p
                if p > 0: t0 = max(t0, t)
                else: t1 = min(t1, t)
    return (t0, t1) if t0 < t1 else None


pt = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
inz = lambda p, z: z[0] <= p[0] <= z[2] and z[1] <= p[1] <= z[3]
def edged(p, z): return min(abs(p[0] - z[0]), abs(p[0] - z[2]), abs(p[1] - z[1]), abs(p[1] - z[3]))


# ---- (A)
A = {}
for c in by:
    z = zone[c]; pl = padl[c]
    dd = {"pad": 0.0, "other": 0.0}; oo = {"pad": 0.0, "other": 0.0}
    perdes = collections.defaultdict(lambda: [0.0, 0.0]); perour = collections.defaultdict(lambda: [0.0, 0.0])
    for (n, l, a, b, w) in trk:
        if n in nets[c]:
            iv = clip(a, b, z)
            if iv:
                x = math.dist(a, b) * (iv[1] - iv[0]); k = "pad" if l == pl else "other"
                dd[k] += x; perdes[n][0 if k == "pad" else 1] += x
    for s in lay:
        if s["net"] in nets[c]:
            iv = clip(s["a"], s["b"], z)
            if iv:
                x = math.dist(s["a"], s["b"]) * (iv[1] - iv[0]); k = "pad" if s["layer"] == pl else "other"
                oo[k] += x; perour[s["net"]][0 if k == "pad" else 1] += x
    vin, vout = [], []
    for r in by[c]:
        for vp in r["via_pos"]:
            (vin if inz(vp, z) else vout).append(round(edged(vp, z), 2))
    A[c] = dict(zone=[round(x, 1) for x in z], padlayer=pl, des=dd, ours=oo, des_first_via_in=len(vin), des_first_via_out=len(vout),
                des_via_edge_dist=sorted(vin + [-x for x in vout]), per_net_des={k: [round(x, 1) for x in v] for k, v in perdes.items()},
                per_net_ours={k: [round(x, 1) for x in v] for k, v in perour.items()})

# ---- (B) moved lay
removed = collections.defaultdict(float)
new = []   # (net, layer, a, b, w, moved)
for s in lay:
    a, b = tuple(s["a"]), tuple(s["b"]); cuts = [0.0, 1.0]
    for c, z in zone.items():
        iv = clip(a, b, z)
        if iv: cuts += list(iv)
    cuts = sorted(set(round(t, 9) for t in cuts))
    for t0, t1 in zip(cuts, cuts[1:]):
        if t1 - t0 < 1e-6: continue
        pm = pt(a, b, (t0 + t1) / 2); L = s["layer"]; moved = False
        for c, z in zone.items():
            if inz(pm, z):
                moved = True; c2 = c
                break
        if moved:
            removed[c2] += math.dist(a, b) * (t1 - t0)
            continue
        new.append((s["net"], L, pt(a, b, t0), pt(a, b, t1), s["w"], False))
cv = []
byn = collections.defaultdict(list)
for q in new: byn[q[0]].append(q)
for n, L in byn.items():
    pts = collections.defaultdict(set)
    for q in L:
        for p in (q[2], q[3]): pts[(round(p[0], 2), round(p[1], 2))].add(q[1])
    for p, ls in pts.items():
        if len(ls) > 1: cv.append((n, p, VD))
pinv = []
for r in rows:
    if r["th"] or not r.get("via_pos"): continue
    pinv.append((r["net"], tuple(r["via_pos"][0]), VD))
import sys
NOPIN = "nopin" in sys.argv
allv = cv if NOPIN else cv + pinv
bad = set()
for i, u in enumerate(allv):
    for j, v in enumerate(allv):
        if i < j and u[0] != v[0] and math.dist(u[1], v[1]) - VD < CLR - TOL: bad.add(i); bad.add(j)
cl = []; seen = set()
for i in sorted(bad):
    if i in seen: continue
    comp = [i]; seen.add(i); st = [i]
    while st:
        k = st.pop()
        for j in bad:
            if j not in seen and allv[j][0] != allv[k][0] and math.dist(allv[j][1], allv[k][1]) < VD + CLR:
                seen.add(j); comp.append(j); st.append(j)
    cl.append(comp)
spread = []
for comp in cl:
    pts = [allv[i][1] for i in comp]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    ax = 0 if (max(xs) - min(xs)) >= (max(ys) - min(ys)) else 1
    v = sorted(p[ax] for p in pts); span = v[-1] - v[0]
    spread.append(dict(k=len(comp), span=round(span, 2), need_1row=round(max(0, (len(comp) - 1) * 1.0 - span), 2),
                       nets=sorted({allv[i][0] for i in comp}), at=[round(x, 1) for x in pts[0]]))

# ---- fit designer end copper
CAP = 10.0


def copper(net, pad):
    pc = P(pad.GetPosition()); lays = {D.GetLayerName(l) for l in pad.GetLayerSet().Seq()}
    segs = [s for s in trk if s[0] == net]; pieces, vias, seen, fr = [], [], set(), []
    for i, s in enumerate(segs):
        if s[1] in lays and dseg(pc, s[2], s[3]) <= max(s[4] / 2, 0.15) + 0.01: fr.append(i); seen.add(i)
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


pads = list(D.GetPads())


def hits(pieces, vias, net):
    h = []
    for (n, l, a, c, w) in pieces:
        for (n2, l2, e, f, w2, mv) in new:
            if n2 != net and l2 == l and sdist(a, c, e, f) - w / 2 - w2 / 2 < CLR - TOL: h.append("track-moved" if mv else "track-kept")
        for (n2, p, d) in allv:
            if n2 != net and dseg(p, a, c) - w / 2 - d / 2 < CLR - TOL: h.append("cut-via")
    for (n, p, d) in vias:
        for (n2, l2, e, f, w2, mv) in new:
            if n2 != net and dseg(p, e, f) - d / 2 - w2 / 2 < CLR - TOL: h.append("via-vs-moved" if mv else "via-vs-kept")
        for (n2, p2, d2) in allv:
            if n2 != net and math.dist(p, p2) - d / 2 - d2 / 2 < CLR - TOL: h.append("via-vs-cutvia")
    return h


res = collections.defaultdict(lambda: [0, 0, collections.Counter()])
for r in rows:
    pad = [p for p in pads if p.GetNetname() == r["net"] and p.GetParentFootprint().GetReference() == r["comp"] and p.GetNumber() == r["pad"]][0]
    pieces, vias = copper(r["net"], pad)
    h = hits(pieces, vias, r["net"])
    g = r["comp"] + ("(TH)" if r["th"] else "(SMD)")
    res[g][0] += 1; res[g][1] += (not h); res[g][2].update(set(h))


def pad_hit(q):
    n, l, a, b, w, mv = q
    for p in pads:
        if p.GetNetname() == n: continue
        if not p.IsOnLayer(pcbnew.F_Cu if l == "F.Cu" else pcbnew.B_Cu): continue
        bb = p.GetBoundingBox(); x0, y0, x1, y1 = mm(bb.GetX()), mm(bb.GetY()), mm(bb.GetRight()), mm(bb.GetBottom())
        m = w / 2 + CLR - TOL
        k = max(2, int(math.dist(a, b) / 0.05))
        for i in range(k + 1):
            x, y = pt(a, b, i / k)
            if x0 - m <= x <= x1 + m and y0 - m <= y <= y1 + m: return True
    return False


tot = sum(math.dist(q[2], q[3]) for q in new); mvd = sum(math.dist(q[2], q[3]) for q in new if q[5])
padconf = sum(math.dist(q[2], q[3]) for q in new if pad_hit(q))
vl = 0
for (n, p, d) in pinv:
    for q in new:
        if q[0] != n and dseg(p, q[2], q[3]) - d / 2 - q[4] / 2 < CLR - TOL: vl += 1; break
out = dict(A=A, fit={g: [v[0], v[1], dict(v[2])] for g, v in res.items()}, cut_vias=len(cv), pin_vias=len(pinv), clash_vias=len(bad),
           clusters=spread, total_mm=round(tot, 1), moved_mm=round(mvd, 1), moved_pad_conflict_mm=round(padconf, 1),
           removed={k: round(v, 1) for k, v in removed.items()}, pin_via_lane=vl, nvia_pin=len(pinv), orig_mm=round(sum(math.dist(s["a"], s["b"]) for s in lay), 1))
json.dump(out, open("runs/builder/e469/s1_cut.json" if NOPIN else "runs/builder/e469/s1_pin.json", "w"), indent=1)
for c, a in A.items():
    print(c, a["zone"], a["padlayer"], "des", {k: round(v, 1) for k, v in a["des"].items()}, "ours", {k: round(v, 1) for k, v in a["ours"].items()},
          "via in/out", a["des_first_via_in"], a["des_first_via_out"])
for g, v in sorted(res.items()): print(g, v[0], v[1], dict(v[2]))
print({k: out[k] for k in ("cut_vias", "pin_vias", "clash_vias", "total_mm", "moved_mm", "moved_pad_conflict_mm", "orig_mm", "removed", "pin_via_lane", "nvia_pin")})
print(len(spread), "clusters; max need", max([s["need_1row"] for s in spread] or [0]))
