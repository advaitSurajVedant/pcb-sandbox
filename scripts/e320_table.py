"""E320: why Aleste's blocked bus groups fail. No routing. Run: /usr/bin/python3 scripts/e320_table.py
Reproduces E318's groups (lane_ribbon_lay.groups_of), then per blocked group: chain, designer copper,
first obstacle of each wire's straight pin-to-pin line (better of F/B), designer via rows by part pair."""
import sys, json, math, collections
from pathlib import Path
sys.path.insert(0, ".")
import pcbnew
from router.fr_keepout import lane_ribbon_lay as L
ap = L.ap
tomm = L.tomm
INP = "runs/builder/e318/L/input.kicad_pcb"
DES = "runs/fixtures/Aleste-520EX_aleste/raw.kicad_pcb"
E = json.load(open("runs/builder/e318/lanes.json"))
board = pcbnew.LoadBoard(INP)
bi = ap.parse_board(Path(INP))
bundles = ap.find_bundles(bi, INP, ap.ratsnest(bi, max_pads=5000))
groups = L.groups_of(bundles)
order = sorted(groups, key=lambda g: -sum(bundles[i]["wires"] for i in g))
pads = list(board.GetPads())
padbox = []
for p in pads:
    bb = p.GetBoundingBox()
    padbox.append((tomm(bb.GetLeft()), tomm(bb.GetTop()), tomm(bb.GetRight()), tomm(bb.GetBottom()), p))
ns = board.GetDesignSettings().m_NetSettings


def pad_at(x, y):
    best = None
    for p in pads:
        q = p.GetPosition()
        d = math.hypot(tomm(q.x) - x, tomm(q.y) - y)
        if d < 0.3 and p.GetNetCode() != 0 and (best is None or d < best[0]):
            best = (d, p)
    return best[1] if best else None


outl = pcbnew.SHAPE_POLY_SET()
board.GetBoardPolygonOutlines(outl)
edge_pts = [(tomm(outl.CVertex(i).x), tomm(outl.CVertex(i).y)) for i in range(outl.FullPointCount())]


def seg_d(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    l2 = dx * dx + dy * dy
    t = 0 if l2 == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / l2))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def edge_d(p):
    return min(seg_d(p, edge_pts[i], edge_pts[(i + 1) % len(edge_pts)]) for i in range(len(edge_pts)))


def inside(p):
    c = False
    for i in range(len(edge_pts)):
        a, b = edge_pts[i], edge_pts[(i + 1) % len(edge_pts)]
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]:
            c = not c
    return c


rules = []
for z in board.Zones():
    if z.GetIsRuleArea() and z.GetDoNotAllowTracks():
        bb = z.GetBoundingBox()
        rules.append((z, [tomm(bb.GetLeft()), tomm(bb.GetTop()), tomm(bb.GetRight()), tomm(bb.GetBottom())]))
lanes = collections.defaultdict(list)
for ln in E["lanes"]:
    lanes[ln["layer"]].append(ln["pts"])


def lane_d(p, layer):
    return min((seg_d(p, pl[i], pl[i + 1]) for pl in lanes[layer] for i in range(len(pl) - 1)), default=9e9)


def first_obstacle(a, b, own_net, grp_nets, w, clr, layer):
    Ld = math.hypot(b[0] - a[0], b[1] - a[1])
    n = max(2, int(Ld / 0.1))
    m = w / 2 + clr
    lid = pcbnew.F_Cu if layer == "F.Cu" else pcbnew.B_Cu
    boxes = [(l_ - m, t_ - m, r_ + m, b_ + m, p) for l_, t_, r_, b_, p in padbox if p.IsOnLayer(lid) and p.GetNetCode() != own_net]
    for k in range(n + 1):
        x = a[0] + (b[0] - a[0]) * k / n
        y = a[1] + (b[1] - a[1]) * k / n
        t = Ld * k / n
        for l_, t_, r_, b_, p in boxes:
            if l_ < x < r_ and t_ < y < b_:
                return t, ("own_group_pad" if p.GetNetCode() in grp_nets else "other_net_pad")
        if lane_d((x, y), layer) < w + clr - 0.03:
            return t, "other_lane"
        if not inside((x, y)) or edge_d((x, y)) < m:
            return t, "board_edge"
        for z, bx in rules:
            if bx[0] < x < bx[2] and bx[1] < y < bx[3] and z.GetLayerSet().Contains(lid):
                return t, "keepout"
    return Ld, "none"


d = ap.parse_board(Path(DES))
segs = ap._segs_by_net(d)
vias = collections.defaultdict(list)
for v in d["vias"]:
    vias[d["nets"][v[4]]].append(v)
drows = json.load(open("runs/builder/e315/viarows_designer.json"))
rowpairs = collections.Counter()
for r in drows:
    if r["vias_in_rows"]:
        rowpairs[frozenset((r["a"], r["b"]))] += 1
netpads = collections.defaultdict(list)
for p in pads:
    nm = p.GetNetname()
    if nm:
        netpads[nm].append((tomm(p.GetPosition().x), tomm(p.GetPosition().y), p.GetParentFootprint().GetReference()))


def trunk_chips(net):
    """most chips whose pads of this net one same-layer connected piece of designer copper (no via) touches"""
    sg = segs.get(net, [])
    best = 0
    for lay in {t[5] for t in sg}:
        S = [t for t in sg if t[5] == lay]
        par_ = list(range(len(S)))
        def f(x):
            while par_[x] != x:
                par_[x] = par_[par_[x]]; x = par_[x]
            return x
        ends = collections.defaultdict(list)
        for i, t in enumerate(S):
            for p in ((round(t[0], 2), round(t[1], 2)), (round(t[2], 2), round(t[3], 2))):
                ends[p].append(i)
        for l_ in ends.values():
            for j in l_[1:]:
                par_[f(j)] = f(l_[0])
        comps = collections.defaultdict(list)
        for i in range(len(S)):
            comps[f(i)].append(S[i])
        for c in comps.values():
            chips = set()
            for px, py, ref in netpads[net]:
                if any(seg_d((px, py), (t[0], t[1]), (t[2], t[3])) < 0.3 for t in c):
                    chips.add(ref)
            best = max(best, len(chips))
    return best


recs = []
for gi, (g, rec) in enumerate(zip(order, E["groups"])):
    bs = [bundles[i] for i in g]
    S = rec.get("part")
    wires = []
    for b in bs:
        na, fa = (b["ends_a"], b["ends_b"]) if b["a"] == S else (b["ends_b"], b["ends_a"])
        wires += list(zip(na, fa))
    seen, uw = set(), []
    for ne, fe in wires:
        p, q = pad_at(*ne), pad_at(*fe)
        if p is None or q is None or p.GetNetCode() != q.GetNetCode() or p.GetNetCode() in seen:
            continue
        seen.add(p.GetNetCode())
        uw.append((ne, fe, p, q))
    recs.append((gi, rec, uw))
bad = [gi for gi, rec, uw in recs if len(uw) != rec["wires"]]
par = list(range(len(recs)))


def find(x):
    while par[x] != x:
        par[x] = par[par[x]]
        x = par[x]
    return x


netgroups = collections.defaultdict(list)
for gi, rec, uw in recs:
    for u in uw:
        netgroups[u[2].GetNetname()].append(gi)
for gl in netgroups.values():
    for x in gl[1:]:
        par[find(x)] = find(gl[0])
comp = collections.defaultdict(list)
for gi, rec, uw in recs:
    comp[find(gi)].append(gi)
tot = collections.Counter()
out = []
for gi, rec, uw in recs:
    if rec.get("laid") or rec.get("why") not in ("short_blocked", "no_path"):
        continue
    nets = [u[2].GetNetname() for u in uw]
    gset = {u[2].GetNetCode() for u in uw}
    chips = set()
    for c in comp[find(gi)]:
        chips |= set(recs[c][1].get("parts", []))
    nclass = ns.GetEffectiveNetClass(uw[0][2].GetNetname())
    w, clr = tomm(nclass.GetTrackWidth()), tomm(nclass.GetClearance())
    dl = collections.Counter()
    dm = 0.0
    dv = 0
    tcs = []
    for n in nets:
        for s in segs.get(n, []):
            dl[s[5]] += 1
            dm += math.hypot(s[2] - s[0], s[3] - s[1])
        dv += len(vias.get(n, []))
        tcs.append(trunk_chips(n))
    kinds = collections.Counter()
    for ne, fe, p, q in uw:
        best = None
        for layer in ("F.Cu", "B.Cu"):
            r = first_obstacle(ne, fe, p.GetNetCode(), gset, w, clr, layer)
            if best is None or r[0] > best[0]:
                best = r
        kinds[best[1]] += 1
    chained = [len(netgroups[n]) > 1 for n in nets]
    parts = rec.get("parts", [rec.get("part")])
    pset = set(parts)
    out.append(dict(group=gi, parts="-".join(parts), why=rec["why"], wires=len(uw), chain_groups=len(comp[find(gi)]),
                    chain_chips=len(chips), chained_nets=sum(chained), des_layers=dict(dl), des_mm=round(dm, 1), des_vias=dv,
                    trunk_nets=sum(1 for t in tcs if t >= 3), chained_trunk_nets=sum(1 for t, c in zip(tcs, chained) if t >= 3 and c),
                    first_obstacle=dict(kinds), rows_touched=sum(c for k, c in rowpairs.items() if k <= pset)))
Path("runs/builder/e320").mkdir(parents=True, exist_ok=True)
with open("runs/builder/e320/table.md", "w") as f:
    f.write("| grp | parts | why | wires | chain grp/chips | chained nets | designer segs by layer | des mm | des vias | trunk nets (3+ chips) | chained+trunk | first obstacle | via rows |\n|-|-|-|-|-|-|-|-|-|-|-|-|-|\n")
    for r in out:
        f.write("| %d | %s | %s | %d | %d/%d | %d | %s | %s | %d | %d | %d | %s | %d |\n" % (r["group"], r["parts"], r["why"], r["wires"], r["chain_groups"], r["chain_chips"], r["chained_nets"], r["des_layers"], r["des_mm"], r["des_vias"], r["trunk_nets"], r["chained_trunk_nets"], r["first_obstacle"], r["rows_touched"]))
sb = [r for r in out if r["why"] == "short_blocked"]
npth = [r for r in out if r["why"] == "no_path"]
fo = lambda rs: dict(sum((collections.Counter(r["first_obstacle"]) for r in rs), collections.Counter()))
summary = dict(groups_short_blocked=len(sb), wires_short_blocked=sum(r["wires"] for r in sb), groups_no_path=len(npth),
               wires_no_path=sum(r["wires"] for r in npth), short_blocked_chained_wires=sum(r["chained_nets"] for r in sb),
               short_blocked_trunk_wires=sum(r["trunk_nets"] for r in sb),
               short_blocked_chained_trunk_wires=sum(r["chained_trunk_nets"] for r in sb), bar=120,
               first_obstacle_short_blocked=fo(sb), first_obstacle_no_path_straight=fo(npth),
               max_chain_chips=max((r["chain_chips"] for r in out), default=0), count_mismatch_groups=bad)
json.dump(summary, open("runs/builder/e320/summary.json", "w"), indent=1)
print(json.dumps(summary))
