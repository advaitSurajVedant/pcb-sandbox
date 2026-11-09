"""E469 s2 (/usr/bin/python3, pcbnew): exit areas computed from own pins. Per part: stub on pad layer -> via row (>=1.0 pitch)
-> fan back to 0.45 lanes. Cut lay inside areas, lay the pieces, count fit/joins/pad hits. Writes runs/builder/e469/s2.json."""
import json, math, collections, pcbnew
mm = pcbnew.ToMM
D = pcbnew.LoadBoard("runs/fixtures/karabas-nano_karabas-nano-revB/raw.kicad_pcb")
CLR = 0.2; TOL = 0.002; VD = 0.8; M = 0.3; VP = 1.0; LANE = 0.45; TW = 0.15
rows = json.load(open("runs/builder/e468/s1.json"))
lay = json.load(open("data/trunks-e465/karabas.json"))["segments"]
P = lambda v: (mm(v.x), mm(v.y))
trk = [(t.GetNetname(), D.GetLayerName(t.GetLayer()), P(t.GetStart()), P(t.GetEnd()), mm(t.GetWidth())) for t in D.GetTracks() if t.GetClass() != "PCB_VIA"]
dviap = [(v.GetNetname(), P(v.GetPosition()), mm(v.GetWidth(pcbnew.F_Cu))) for v in D.GetTracks() if v.GetClass() == "PCB_VIA"]
pads = list(D.GetPads())
other = lambda l: "B.Cu" if l == "F.Cu" else "F.Cu"


def dseg(p, a, c):
    dx, dy = c[0] - a[0], c[1] - a[1]
    t = 0 if dx == dy == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.dist(p, (a[0] + t * dx, a[1] + t * dy))


def sdist(a, c, e, f):
    def cr(o, p, q): return (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0])
    if cr(a, c, e) * cr(a, c, f) < 0 and cr(e, f, a) * cr(e, f, c) < 0: return 0.0
    return min(dseg(a, e, f), dseg(c, e, f), dseg(e, a, c), dseg(f, a, c))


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

# ---- own exit geometry per pin
by = collections.defaultdict(dict)
for r in rows: by[r["comp"]][r["pad"]] = r
ends = collections.defaultdict(list)   # net -> lay endpoints
for s in lay: ends[s["net"]].extend([tuple(s["a"]), tuple(s["b"])])
padobj = {}
for p in pads: padobj[(p.GetParentFootprint().GetReference(), p.GetNumber())] = p
groups = []   # dict(comp, th, pins=[...], zone, rows)
pieces = []   # (net, layer, a, b, w)
pcomp = []   # comp per piece (4 per pin)
vcomp = []
vias = []     # (net, pos, d)
pininfo = {}
for c, L in by.items():
    th = next(iter(L.values()))["th"]
    pl = next(iter(L.values()))["first"][0][2]
    pin = []
    for num, r in L.items():
        po = padobj[(c, num)]; pc = P(po.GetPosition())
        sz = po.GetSize(); half = max(mm(sz.x), mm(sz.y)) / 2
        e = min(ends[r["net"]], key=lambda q: math.dist(q, pc))
        d = (e[0] - pc[0], e[1] - pc[1]); n = math.hypot(*d) or 1
        d = (d[0] / n, d[1] / n)
        ax = 0 if abs(d[0]) >= abs(d[1]) else 1; sg = 1 if d[ax] > 0 else -1
        pin.append(dict(net=r["net"], num=num, pc=pc, half=half, ax=ax, sg=sg, e=e))
    # rows: pads sharing a coordinate; the larger collinear set wins; outward = vote of ribbon-end direction
    cnt = {}
    for q in pin:
        for a2 in (0, 1): cnt[(a2, round(q["pc"][a2], 1))] = cnt.get((a2, round(q["pc"][a2], 1)), 0) + 1
    gk = collections.defaultdict(list)
    for q in pin:
        best = max((0, 1), key=lambda a2: (cnt[(a2, round(q["pc"][a2], 1))], a2 == q["ax"]))
        if cnt[(best, round(q["pc"][best], 1))] < 2: best = q["ax"]; key = (best, None, round(q["pc"][best], 1), q["sg"])
        else: key = (best, "row", round(q["pc"][best], 1), 0)
        gk[key].append(q)
    gk2 = {}
    for (a2, kind, rc, sg0), G in gk.items():
        ax = a2
        sg = sg0 or (1 if sum(q["e"][ax] - q["pc"][ax] for q in G) > 0 else -1)
        gk2[(ax, sg, rc)] = G
    gk = gk2
    for (ax, sg, _), G in gk.items():
        lat = 1 - ax
        G.sort(key=lambda q: q["pc"][lat])
        tgt = [];
        for q in G:
            t = q["pc"][lat]
            if tgt and t < tgt[-1] + VP: t = tgt[-1] + VP
            tgt.append(t)
        # re-center the pushed run on the pad centroid
        sh = (sum(q["pc"][lat] for q in G) - sum(tgt)) / len(G)
        tgt = [t + sh for t in tgt]
        # fix any pair now closer than VP after recentre (pads far apart): re-push
        for i in range(1, len(tgt)):
            if tgt[i] < tgt[i - 1] + VP: tgt[i] = tgt[i - 1] + VP
        s0 = max(q["half"] for q in G) + CLR + VD / 2 + 0.05
        fan1 = max(abs(t - q["pc"][lat]) for t, q in zip(tgt, G))
        # lanes: LANE pitch centred on the via row
        ctr = sum(tgt) / len(tgt)
        lanes = [ctr + (i - (len(G) - 1) / 2) * LANE for i in range(len(G))]
        fan2 = max(abs(t - l) for t, l in zip(tgt, lanes))
        pts = []
        for q, t, ln in zip(G, tgt, lanes):
            pc = q["pc"]
            base = pc[ax]
            va = [0, 0]; va[ax] = base + sg * (s0 + fan1); va[lat] = t     # stub: pad -> fan -> via at depth s0+fan1
            sa = [0, 0]; sa[ax] = base + sg * s0; sa[lat] = pc[lat]       # straight run to s0, then diagonal
            lb = [0, 0]; lb[ax] = va[ax] + sg * (VD / 2 + CLR + fan2); lb[lat] = ln
            lm = [0, 0]; lm[ax] = va[ax] + sg * (VD / 2 + CLR); lm[lat] = t
            pieces.append((q["net"], pl, pc, tuple(sa), TW)); pieces.append((q["net"], pl, tuple(sa), tuple(va), TW))
            pieces.append((q["net"], other(pl), tuple(va), tuple(lm), TW)); pieces.append((q["net"], other(pl), tuple(lm), tuple(lb), TW))
            vias.append((q["net"], tuple(va), VD)); vcomp.append(c); pcomp.extend([c] * 4)
            pts += [pc, tuple(va), tuple(lb)]
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        z = [min(xs) - VD / 2 - M, min(ys) - VD / 2 - M, max(xs) + VD / 2 + M, max(ys) + VD / 2 + M]
        depth = z[3] - z[1] if ax == 1 else z[2] - z[0]
        groups.append(dict(comp=c, th=th, pl=pl, n=len(G), ax=ax, sg=sg, pitch=round(min([G[i + 1]["pc"][lat] - G[i]["pc"][lat] for i in range(len(G) - 1)] or [0]), 3),
                           zone=z, depth=round(depth, 2), s0=round(s0, 2), fan1=round(fan1, 2), fan2=round(fan2, 2), nets={q["net"] for q in G}, comp_net={(c, q["net"]) for q in G}))

zones = [g["zone"] for g in groups]
# ---- cut lay inside zones
new = []; removed = collections.defaultdict(float)
for s in lay:
    a, b = tuple(s["a"]), tuple(s["b"]); cuts = [0.0, 1.0]
    for z in zones:
        iv = clip(a, b, z)
        if iv: cuts += list(iv)
    cuts = sorted(set(round(t, 9) for t in cuts))
    for t0, t1 in zip(cuts, cuts[1:]):
        if t1 - t0 < 1e-6: continue
        pm = pt(a, b, (t0 + t1) / 2); gi = next((i for i, z in enumerate(zones) if inz(pm, z)), None)
        if gi is not None: removed[groups[gi]["comp"]] += math.dist(a, b) * (t1 - t0); continue
        new.append((s["net"], s["layer"], pt(a, b, t0), pt(a, b, t1), s["w"]))
orig = sum(math.dist(s["a"], s["b"]) for s in lay)
tot_new = sum(math.dist(q[2], q[3]) for q in new)
# pieces we add that are ribbon (far-layer, lane part): count toward ribbon mm
fan_ribbon = sum(math.dist(p[2], p[3]) for p in pieces if p[1] == other(pl) and False)

# ---- designer copper inside same zones
des = collections.defaultdict(lambda: [0.0, 0.0])
for g in groups:
    for (n, l, a, b, w) in trk:
        if n in g["nets"]:
            iv = clip(a, b, g["zone"])
            if iv: des[g["comp"]][0 if l == g["pl"] else 1] += math.dist(a, b) * (iv[1] - iv[0])

# ---- fit: our pieces/vias vs remaining lay + each other + other pads
bad_mut = []
allp = [("p",) + p for p in pieces]
clash = collections.defaultdict(int)
netcomp = {}
for g in groups:
    for n in g["nets"]: netcomp[n] = g["comp"]
for i, (n, l, a, b, w) in enumerate(pieces):
    c = pcomp[i]; bad = False
    for (n2, l2, e, f, w2) in new + pieces[:i] + pieces[i + 1:]:
        if n2 != n and l2 == l and sdist(a, b, e, f) - w / 2 - w2 / 2 < CLR - TOL: bad = True; break
    if not bad:
        for (n2, p, d) in vias:
            if n2 != n and dseg(p, a, b) - w / 2 - d / 2 < CLR - TOL: bad = True; break
    if bad: clash[(c, n)] += 1
for i, (n, p, d) in enumerate(vias):
    bad = False; c = vcomp[i]
    for (n2, l2, e, f, w2) in new:
        if n2 != n and dseg(p, e, f) - d / 2 - w2 / 2 < CLR - TOL: bad = True; break
    for j, (n2, p2, d2) in enumerate(vias):
        if j != i and n2 != n and math.dist(p, p2) - d / 2 - d2 / 2 < CLR - TOL: bad = True
    for (n2, l2, e, f, w2) in pieces:
        if n2 != n and dseg(p, e, f) - d / 2 - w2 / 2 < CLR - TOL: bad = True
    # other-net pads (via is through)
    for pa in pads:
        if pa.GetNetname() != n:
            bb = pa.GetBoundingBox(); x0, y0, x1, y1 = mm(bb.GetX()), mm(bb.GetY()), mm(bb.GetRight()), mm(bb.GetBottom())
            m = d / 2 + CLR - TOL
            if x0 - m <= p[0] <= x1 + m and y0 - m <= p[1] <= y1 + m: bad = True; clash[("padvia", c, n)] += 1
    if bad: clash[(c, n)] += 1


def pad_hit_pt(n, l, a, b, w):
    k = max(2, int(math.dist(a, b) / 0.05)); hit = 0
    for pa in pads:
        if pa.GetNetname() == n: continue
        if not pa.IsOnLayer(pcbnew.F_Cu if l == "F.Cu" else pcbnew.B_Cu): continue
        bb = pa.GetBoundingBox(); x0, y0, x1, y1 = mm(bb.GetX()), mm(bb.GetY()), mm(bb.GetRight()), mm(bb.GetBottom())
        m = w / 2 + CLR - TOL
        for i in range(k + 1):
            x, y = pt(a, b, i / k)
            if x0 - m <= x <= x1 + m and y0 - m <= y <= y1 + m: return True
    return False


ph = collections.Counter(); phn = set()
for i, (n, l, a, b, w) in enumerate(pieces):
    if pad_hit_pt(n, l, a, b, w): ph[pcomp[i]] += 1; phn.add((pcomp[i], n))
# own-piece pad hits excluding own part's pads are counted; remaining lay hits
lay_ph = sum(math.dist(q[2], q[3]) for q in new if pad_hit_pt(q[0], q[1], q[2], q[3], q[4]))
# joins: a pin is joined if its stub+via+fan has no clash and its lane end is within a ribbon endpoint of the cut lay (<=0.6 mm)
joined = collections.Counter(); fit = collections.Counter(); tot = collections.Counter()
lane_gap = {}
for g in groups:
    pass
pn = {}
for i in range(0, len(pieces), 4):
    n = pieces[i][0]; lb = pieces[i + 3][3]
    c = pcomp[i]; g = next(g for g in groups if g["comp"] == c and n in g["nets"]); key = c + ("(TH)" if g["th"] else "(SMD)")
    tot[key] += 1
    if not clash.get((c, n)) and (c, n) not in phn: fit[key] += 1
    near = [math.dist(lb, q[2 if True else 3]) for q in new if q[0] == n] + [math.dist(lb, q[3]) for q in new if q[0] == n]
    if not clash.get((c, n)) and (c, n) not in phn and near and min(near) <= 2.0: joined[key] += 1
    pn[c + n] = round(min(near), 2) if near else None
ph_mm = {}
out = dict(groups=[{k: (v if k not in ("nets", "comp_net") else sorted(map(str, v))) for k, v in g.items()} for g in groups],
           removed={k: round(v, 1) for k, v in removed.items()}, orig_mm=round(orig, 1), new_mm=round(tot_new, 1), lay_pad_hit_mm=round(lay_ph, 1),
           des_in_zone={k: [round(x, 1) for x in v] for k, v in des.items()}, fit=dict(fit), joined=dict(joined), total=dict(tot),
           own_pad_hit_pieces=dict(ph), clash=dict((str(k), v) for k, v in clash.items()), pad_hit_pins=sorted(str(x) for x in phn), lane_gap=pn)
json.dump(out, open("runs/builder/e469/s2.json", "w"), indent=1)
for g in groups: print(g["comp"], "TH" if g["th"] else "SMD", "ax", g["ax"], g["sg"], "n", g["n"], "pitch", g["pitch"], "depth", g["depth"], "s0", g["s0"], "f1", g["fan1"], "f2", g["fan2"])
print("removed", out["removed"], "orig", out["orig_mm"], "new", out["new_mm"], "ladies", out["lay_pad_hit_mm"])
print("des", out["des_in_zone"], "sum", round(sum(v[0] + v[1] for v in des.values()), 1))
print("fit", dict(fit), "joined", dict(joined), "tot", dict(tot))
print("ownpadhit", dict(ph), "clash", len(clash))
