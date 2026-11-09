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


# ---- pins (dedup comp,pad)
pins = {}
for r in rows: pins.setdefault((r["comp"], r["pad"]), r)
lay_ends = collections.defaultdict(list)   # net -> (pt, layer)
for s in lay:
    lay_ends[s["net"]].append((tuple(s["a"]), s["layer"])); lay_ends[s["net"]].append((tuple(s["b"]), s["layer"]))
padobj = {(p.GetParentFootprint().GetReference(), p.GetNumber()): p for p in pads}
LAB = {(0, 1): "E", (0, -1): "W", (1, 1): "S", (1, -1): "N"}


def pad_hit_pt(n, l, a, b, w):
    k = max(2, int(math.dist(a, b) / 0.05))
    for pa in pads:
        if pa.GetNetname() == n or not pa.IsOnLayer(pcbnew.F_Cu if l == "F.Cu" else pcbnew.B_Cu): continue
        bb = pa.GetBoundingBox(); x0, y0, x1, y1 = mm(bb.GetX()), mm(bb.GetY()), mm(bb.GetRight()), mm(bb.GetBottom())
        m = w / 2 + CLR - TOL
        for i in range(k + 1):
            x, y = pt(a, b, i / k)
            if x0 - m <= x <= x1 + m and y0 - m <= y <= y1 + m: return True
    return False


def via_pad_hit(n, p, d):
    for pa in pads:
        if pa.GetNetname() != n:
            bb = pa.GetBoundingBox(); m = d / 2 + CLR - TOL
            if mm(bb.GetX()) - m <= p[0] <= mm(bb.GetRight()) + m and mm(bb.GetY()) - m <= p[1] <= mm(bb.GetBottom()) + m: return True
    return False


def build(G, ax, sg):
    """G: pin dicts of one row. Returns pieces (pin,net,layer,a,b,w), vias (pin,net,pos), pts, params; sets q['lb']."""
    lat = 1 - ax
    G = sorted(G, key=lambda q: q["pc"][lat])
    tgt = []
    for q in G:
        t = q["pc"][lat]
        if tgt and t < tgt[-1] + VP: t = tgt[-1] + VP
        tgt.append(t)
    sh = (sum(q["pc"][lat] for q in G) - sum(tgt)) / len(G); tgt = [t + sh for t in tgt]
    for i in range(1, len(tgt)):
        if tgt[i] < tgt[i - 1] + VP: tgt[i] = tgt[i - 1] + VP
    anyvia = any(q["via"] for q in G)
    s0 = max(q["half"] for q in G) + CLR + (VD / 2 if anyvia else TW / 2) + 0.05
    fan1 = max(abs(t - q["pc"][lat]) for t, q in zip(tgt, G)) if anyvia else 0
    ctr = sum(tgt) / len(tgt) if anyvia else sum(q["pc"][lat] for q in G) / len(G)
    lanes = [ctr + (i - (len(G) - 1) / 2) * LANE for i in range(len(G))]
    fan2 = max(abs((t if anyvia else q["pc"][lat]) - l) for t, q, l in zip(tgt, G, lanes))
    pcs, vs, pts = [], [], []

    def mk(a_v, l_v): return (a_v, l_v) if ax == 0 else (l_v, a_v)
    for q, t, ln in zip(G, tgt, lanes):
        pc = q["pc"]; base = pc[ax]; pin = q["pin"]; n = q["net"]; Lr = q["Lr"]
        sa = mk(base + sg * s0, pc[lat])
        if q["via"]:
            va = mk(base + sg * (s0 + fan1), t); lm = mk(va[ax] + sg * (VD / 2 + CLR), t)
            lb = mk(va[ax] + sg * (VD / 2 + CLR + fan2), ln)
            pcs += [(pin, n, q["pl"], pc, sa, TW), (pin, n, q["pl"], sa, va, TW), (pin, n, Lr, va, lm, TW), (pin, n, Lr, lm, lb, TW)]
            vs.append((pin, n, va)); pts += [pc, va, lb]
        else:
            lb = mk(base + sg * (s0 + fan1 + (VD / 2 + CLR if anyvia else 0.0) + fan2), ln)
            lt = abs(ln - pc[lat]); p1 = mk(sa[ax] + sg * lt, ln)
            pcs += [(pin, n, Lr, pc, sa, TW), (pin, n, Lr, sa, p1, TW), (pin, n, Lr, p1, lb, TW)]
            pts += [pc, lb]
        q["lb"] = lb
    return pcs, vs, pts, dict(s0=round(s0, 2), fan1=round(fan1, 2), fan2=round(fan2, 2))


def hits(pcs, vs):
    return sum(1 for (pin, n, l, a, b, w) in pcs if pad_hit_pt(n, l, a, b, w)) + 2 * sum(1 for (pin, n, p) in vs if via_pad_hit(n, p, VD))


groups = []
for c in sorted({k[0] for k in pins}):
    L = {k[1]: r for k, r in pins.items() if k[0] == c}
    th = next(iter(L.values()))["th"]; cc = next(iter(L.values()))["comp_c"]
    P0 = []
    for num, r in L.items():
        po = padobj[(c, num)]; pc = P(po.GetPosition()); sz = po.GetSize()
        e, Lr = min(lay_ends[r["net"]], key=lambda q: math.dist(q[0], pc))
        pl = r["first"][0][2]
        fs = r["first"][0]; far = max(fs[:2], key=lambda q: math.dist(q, pc)); dd = (far[0] - pc[0], far[1] - pc[1])
        dax = 0 if abs(dd[0]) >= abs(dd[1]) else 1
        P0.append(dict(net=r["net"], num=num, pin=(c, num), pc=pc, half=max(mm(sz.x), mm(sz.y)) / 2, th=th, Lr=Lr, pl=pl,
                       via=(not th) and Lr != pl, dlab=LAB[(dax, 1 if dd[dax] > 0 else -1)], dvia=r["n_via"] > 0,
                       dvd=round(min([math.dist(pc, v) for v in r["via_pos"]] or [-1]), 2)))
    cnt = collections.Counter((a2, round(q["pc"][a2], 1)) for q in P0 for a2 in (0, 1))
    rowsd = collections.defaultdict(list)
    for q in P0:
        a2 = max((0, 1), key=lambda a: (cnt[(a, round(q["pc"][a], 1))], a == 0))
        if cnt[(a2, round(q["pc"][a2], 1))] < 2: a2 = 0 if q["dlab"] in "EW" else 1
        rowsd[(a2, round(q["pc"][a2], 1))].append(q)
    for (ax, rc), G in rowsd.items():
        off = rc - cc[ax]
        rule = 1 if off > 0 else -1; amb = abs(off) < 0.5
        cand = []
        for sg in (rule, -rule):
            pcs, vs, pts, par = build(G, ax, sg)
            cand.append((hits(pcs, vs), 0 if sg == rule else 1, sg, pcs, vs, pts, par, {q["pin"]: q["lb"] for q in G}))
        h, _, sg, pcs, vs, pts, par, lbs = min(cand, key=lambda x: (x[0], x[1]))
        for q in G: q["lb"] = lbs[q["pin"]]; q["side"] = LAB[(ax, sg)]
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        z = [min(xs) - VD / 2 - M, min(ys) - VD / 2 - M, max(xs) + VD / 2 + M, max(ys) + VD / 2 + M]
        groups.append(dict(comp=c, th=th, ax=ax, sg=sg, rule=rule, amb=amb, flipped=(sg != rule), n=len(G), zone=z, pcs=pcs, vs=vs, G=G, par=par))

zones = [g["zone"] for g in groups]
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
orig = sum(math.dist(s["a"], s["b"]) for s in lay); tot_new = sum(math.dist(q[2], q[3]) for q in new)

# ---- first piece: lane starts AT the fan end lb (start-fan = 0 by construction) and rejoins the old lay with an axis run + one 45 deg bend (no straight patch)
pieces = []; vias = []; conn = {}; connidx = set()
for g in groups:
    for p_ in g["pcs"]: pieces.append(p_)
    vias += g["vs"]
def paths(a, e, ax, sg):
    lat = 1 - ax
    da = (e[ax] - a[ax]) * sg; dl = e[lat] - a[lat]; s = 1 if dl >= 0 else -1; out = []
    def mk(u, v):
        r = [0, 0]; r[ax] = u; r[lat] = v; return tuple(r)
    if da >= abs(dl):
        out.append([a, mk(a[ax] + sg * (da - abs(dl)), a[lat]), e])      # axis run, then 45 deg
        out.append([a, mk(a[ax] + sg * abs(dl), a[lat] + dl), e])         # 45 deg, then axis run
    elif da > 0:
        out.append([a, mk(a[ax] + sg * da, a[lat] + s * da), e])         # 45 deg, then lateral run
        out.append([a, mk(a[ax], e[lat] - s * da), e])
    out.append([a, e])
    return [[p for k, p in enumerate(pp) if k == 0 or math.dist(p, pp[k - 1]) > 1e-6] for pp in out]
def path_ok(pin, n, l, pp):
    return all(conn_ok(pin, n, l, pp[k], pp[k + 1]) for k in range(len(pp) - 1))
def conn_ok(pin, n, l, a, b):
    if pad_hit_pt(n, l, a, b, TW): return False
    for (n2, l2, e, f, w2) in new:
        if n2 != n and l2 == l and sdist(a, b, e, f) - TW / 2 - w2 / 2 < CLR - TOL: return False
    for (pin2, n2, l2, e, f, w2) in pieces:
        if n2 != n and l2 == l and sdist(a, b, e, f) - TW / 2 - w2 / 2 < CLR - TOL: return False
    for (pin2, n2, p) in vias:
        if n2 != n and dseg(p, a, b) - TW / 2 - VD / 2 < CLR - TOL: return False
    return True
def add_path(q, l, pp):
    q["E"] = (pp[-1], l); q["fp"] = pp
    for k in range(len(pp) - 1):
        connidx.add(len(pieces)); pieces.append((q["pin"], q["net"], l, pp[k], pp[k + 1], TW))
    conn[q["pin"]] = round(sum(math.dist(pp[k], pp[k + 1]) for k in range(len(pp) - 1)), 2)
SGN = {}
for g in groups:
    for q in g["G"]: SGN[q["pin"]] = (g["ax"], g["sg"])
for g in groups:
    for q in g["G"]:
        q["E"] = None; ax, sg = SGN[q["pin"]]
        cand = [(e, l) for (n, l, a, b, w) in new if n == q["net"] for e in (a, b) if not any(inz(e, z) for z in zones)]
        cand = sorted(set(cand), key=lambda x: math.dist(x[0], q["lb"]) + (0 if x[1] == q["Lr"] else 100))
        for x in cand[:8]:
            for pp in paths(q["lb"], x[0], ax, sg):
                if path_ok(q["pin"], q["net"], x[1], pp): add_path(q, x[1], pp); break
            if q["E"]: break
        if not q["E"] and cand:
            x = cand[0]; add_path(q, x[1], paths(q["lb"], x[0], ax, sg)[0])

bad = set(); why = collections.defaultdict(set); cclash = set()
for i, (pin, n, l, a, b, w) in enumerate(pieces):
    def flag(k):
        bad.add(pin); why[pin].add(k)
        if i in connidx: cclash.add(pin)
    for (n2, l2, e, f, w2) in new:
        if n2 != n and l2 == l and sdist(a, b, e, f) - w / 2 - w2 / 2 < CLR - TOL: flag("lay")
    for j, (pin2, n2, l2, e, f, w2) in enumerate(pieces):
        if j != i and n2 != n and l2 == l and sdist(a, b, e, f) - w / 2 - w2 / 2 < CLR - TOL: flag("own")
    for (pin2, n2, p) in vias:
        if n2 != n and dseg(p, a, b) - w / 2 - VD / 2 < CLR - TOL: flag("via")
    if pad_hit_pt(n, l, a, b, w): flag("pad")
for (pin, n, p) in vias:
    if via_pad_hit(n, p, VD): bad.add(pin); why[pin].add("viapad")
    for (n2, l2, e, f, w2) in new:
        if n2 != n and dseg(p, e, f) - VD / 2 - w2 / 2 < CLR - TOL: bad.add(pin); why[pin].add("vialay")
    for (pin2, n2, p2) in vias:
        if pin2 != pin and n2 != n and math.dist(p, p2) - VD < CLR - TOL: bad.add(pin); why[pin].add("viavia")


def lay_ph(L): return sum(math.dist(q[2], q[3]) for q in L if pad_hit_pt(q[0], q[1], q[2], q[3], q[4]))


fp_mm = sum(conn.values()); fp_ph = lay_ph([(p[1], p[2], p[3], p[4], p[5]) for i, p in enumerate(pieces) if i in connidx])
lay_ph0 = lay_ph([(s["net"], s["layer"], tuple(s["a"]), tuple(s["b"]), s["w"]) for s in lay]); lay_ph1 = lay_ph(new)
pinsn = collections.Counter(q["net"] for g in groups for q in g["G"])
ends_report = {n: [pinsn[n], len([1 for e in lay_ends[n]])] for n in lay_ends if pinsn[n] != 2}
fit = collections.Counter(); joined = collections.Counter(); tot = collections.Counter(); padhit = collections.Counter(); match = collections.Counter(); fitc = collections.Counter()
table = []
for g in groups:
    key = "TH" if g["th"] else "SMD"
    for q in g["G"]:
        pin = q["pin"]; tot[key] += 1; ok = pin not in bad
        if ok: fit[key] += 1; fitc[pin[0]] += 1
        if ok and q["E"]: joined[key] += 1
        if "pad" in why[pin] or "viapad" in why[pin]: padhit[pin[0]] += 1
        m = q["side"] == q["dlab"]; match[key] += m
        ovd = round(math.dist(q["pc"], next(v[2] for v in vias if v[0] == pin)), 2) if q["via"] else None
        table.append((pin[0], pin[1], q["net"], key, q["dlab"], "Y" if q["dvia"] else "n", q["dvd"], q["side"], "Y" if q["via"] else "n", ovd, "Y" if ok else "n", "Y" if ok and q["E"] else "n", conn.get(pin), ",".join(sorted(why[pin]))))
out = dict(fit=dict(fit), joined=dict(joined), total=dict(tot), fit_by_part=dict(fitc), padhit_pins_by_part=dict(padhit), side_match=dict(match),
           amb=[g["comp"] + str(g["ax"]) for g in groups if g["amb"]], flipped=[g["comp"] + str(g["ax"]) for g in groups if g["flipped"]],
           orig_mm=round(orig, 1), ribbon_mm=round(tot_new, 1), removed={k: round(v, 1) for k, v in removed.items()}, lay_pad_hit_mm_before=round(lay_ph0, 1),
           lay_pad_hit_mm_after=round(lay_ph1 + fp_ph, 1), lay_pad_hit_old_only=round(lay_ph1, 1), first_piece_pad_hit=round(fp_ph, 1), ribbon_plus_first_mm=round(tot_new + fp_mm, 1), start_minus_fan_max=max([abs(math.dist(q["fp"][0], q["lb"])) for g in groups for q in g["G"] if q.get("fp")] or [0]), no_path=[q["pin"] for g in groups for q in g["G"] if not q.get("fp")], nets_ends=ends_report, connector_mm=round(sum(conn.values()), 1), connector_max=max(conn.values() or [0]),
           connector_clash_pins=len(cclash), n_vias=len(vias), table=table)
json.dump(out, open("runs/builder/e469/s4.json", "w"), indent=1)
with open("runs/builder/e469/s4_table.md", "w") as f:
    f.write("| part | pad | net | kind | des side | des via | des via dist | our side | our via | our via dist | fit | joined | connector mm | clash |\n|" + "---|" * 14 + "\n")
    for r in table: f.write("| " + " | ".join(str(x) for x in r) + " |\n")
print({k: v for k, v in out.items() if k != "table"})
