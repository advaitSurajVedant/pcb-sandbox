"""E346: split E345's buckets a and f by plan rule, on the fixed measure (nets with no designer copper skipped in both sums).
python3 scripts/e346_split.py -> runs/builder/e346/table.txt, rows.jsonl  (needs runs/builder/e346/lay from router/e346_run.py)
Reuses scripts/e345_split.py (samples, buckets). Net-length: D = designer mm on bundle nets with designer copper, O = ours.
a-step of a net = the deepest plan step reached by any group that held it (so the step named is the one that finally dropped it):
  uw_filter (never in a group's wire list: no pad at the bundle end / the two ends are on different nets / net already in the group)
  group:<why> (its group was dropped: few, run_short, w_none, ...), nodesign, multivia, valid (exact pad/wire check on the designer's wire),
  edge, via_pad, via_via, other.
f (multi-pin planned nets): designer mm on the bundle pin pair the lay laid vs on another bundle's pin pair of the net vs on other branches."""
import sys, json, math, heapq, collections
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
import e345_split as E
a = E.a
OUT = ROOT / "runs/builder/e346"
import os
ARM = os.environ.get("E346_ARM", "R")
SUF = "" if ARM == "R" else "_" + ARM
DEPTH = {"uw_filter": 0, "group": 1, "nodesign": 2, "multivia": 3, "valid": 4, "edge": 5, "via_pad": 5, "via_via": 5, "nosearch": 5, "other": 6}


def depth(step):
    return DEPTH.get(step.split(":")[0], 6)


def path_segs(segs, vias, P, Q):
    """indices of designer segments on the shortest copper path between pads P and Q (None if not connected)"""
    segs = list(segs)
    pts = {}
    def nid(x, y, L):
        return pts.setdefault((round(x, 2), round(y, 2), L), len(pts))
    adj = collections.defaultdict(list)
    ends = [(s[0], s[1], s[5]) for s in segs] + [(s[2], s[3], s[5]) for s in segs]
    for i, s in enumerate(segs):
        cut = [(0.0, nid(s[0], s[1], s[5])), (1.0, nid(s[2], s[3], s[5]))]
        L = math.hypot(s[2] - s[0], s[3] - s[1])
        for (x, y, l) in ends:   # T junctions: another segment's end lying on this one
            if l == s[5] and L > 0.05 and a._pt_seg(x, y, s) < 0.02:
                t = ((x - s[0]) * (s[2] - s[0]) + (y - s[1]) * (s[3] - s[1])) / (L * L)
                if 0.001 < t < 0.999:
                    cut.append((t, nid(x, y, l)))
        cut.sort()
        for (t0, n0), (t1, n1) in zip(cut, cut[1:]):
            if n0 != n1:
                w = (t1 - t0) * L
                adj[n0].append((n1, w, i)); adj[n1].append((n0, w, i))
    for v in vias:
        ns = [n for (x, y, l), n in pts.items() if abs(x - v[0]) < 0.05 and abs(y - v[1]) < 0.05]
        for p in ns:
            for q in ns:
                if p != q:
                    adj[p].append((q, 0.0, -1))
    def near(pt):
        c = [(math.hypot(x - pt[0], y - pt[1]), n) for (x, y, l), n in pts.items()]
        return [n for d, n in c if d < 0.4]
    src, dst = set(near(P)), set(near(Q))
    if not src or not dst:
        return None
    dist = {n: 0.0 for n in src}
    prev = {}
    h = [(0.0, n) for n in src]
    heapq.heapify(h)
    end = None
    while h:
        d, n = heapq.heappop(h)
        if d > dist.get(n, 9e9):
            continue
        if n in dst:
            end = n; break
        for m, w, i in adj[n]:
            if d + w < dist.get(m, 9e9):
                dist[m] = d + w; prev[m] = (n, i); heapq.heappush(h, (d + w, m))
    if end is None:
        return None
    out = set()
    while end in prev:
        end, i = prev[end]
        if i >= 0:
            out.add(i)
    return out


def seg_mm(segs, idx):
    return sum(math.hypot(segs[i][2] - segs[i][0], segs[i][3] - segs[i][1]) for i in idx)


def samples_idx(segs1, segs2, pitch, clearance=0.15, step=0.25):
    """E345's samples, with the index of the segment of net 1 each sample sits on: (x, y, layer, mm, idx)"""
    out = []
    cell = 2.0
    grid = {}
    for s in segs2:
        for gx in range(int(min(s[0], s[2]) // cell) - 1, int(max(s[0], s[2]) // cell) + 2):
            for gy in range(int(min(s[1], s[3]) // cell) - 1, int(max(s[1], s[3]) // cell) + 2):
                grid.setdefault((gx, gy, s[5]), []).append(s)
    for k, s in enumerate(segs1):
        L = math.hypot(s[2] - s[0], s[3] - s[1])
        if L < 1e-6:
            continue
        ux, uy = (s[2] - s[0]) / L, (s[3] - s[1]) / L
        dmax = max(0.6, 2.5 * (s[4] + clearance), 1.2 * pitch)
        n = max(1, int(L / step))
        for q in range(n):
            px, py = s[0] + ux * (q + 0.5) * L / n, s[1] + uy * (q + 0.5) * L / n
            for o in grid.get((int(px // cell), int(py // cell), s[5]), ()):
                Lo = math.hypot(o[2] - o[0], o[3] - o[1])
                if Lo < 1e-6 or abs(ux * (o[2] - o[0]) / Lo + uy * (o[3] - o[1]) / Lo) < 0.94:
                    continue
                if a._pt_seg(px, py, o) <= dmax:
                    out.append((px, py, s[5], L / n, k)); break
    return out


def board(n, dbg=None):
    wd = OUT / "lay/work" / n / ARM
    des = a._designer(ROOT, "pcbench__" + n) or a._designer(ROOT, n)
    lj = json.loads((wd / "lay.json").read_text().strip().splitlines()[-1])
    bi = a.parse_board(Path(wd / "input.kicad_pcb"))
    bundles = a.find_bundles(bi, str(wd / "input.kicad_pcb"), a.ratsnest(bi, max_pads=5000))
    ob = a._segs_by_net(a.parse_board(wd / "lay.kicad_pcb"))
    dbd = a.parse_board(des)
    db = a._segs_by_net(dbd)
    dvias = collections.defaultdict(list)
    for v in dbd["vias"]:
        if v[4]:
            dvias[dbd["nets"][v[4]]].append(v)
    npads = collections.Counter(bi["nets"][p[7]] for p in bi["pads"] if p[7] and p[7] < len(bi["nets"]))
    planned = set(lj["nets"])
    lanes = collections.defaultdict(list)
    for l in lj["lanes"]:
        lanes[l["net"]].append(l)
    pads = bi["pads"]
    P_ = [(p[0], p[1], bi["nets"][p[7]] if p[7] else "") for p in pads]
    def net_at(pt):
        c = min(P_, key=lambda p: math.hypot(p[0] - pt[0], p[1] - pt[1]))
        return c[2] if math.hypot(c[0] - pt[0], c[1] - pt[1]) < 0.4 else None
    # bundle nets, their bundle pin pairs
    bn, pairs_of = [], collections.defaultdict(list)
    for bd in bundles:
        for k, x in enumerate(bd["nets"]):
            if x not in bn:
                bn.append(x)
            if k < len(bd["ends_a"]) and k < len(bd["ends_b"]):
                pairs_of[x].append((tuple(bd["ends_a"][k]), tuple(bd["ends_b"][k])))
    nod = {x for x in bn if not db.get(x)}
    # the a-step of each bundle net
    recs = lj["groups"]
    step = {}
    for x in bn:
        if x in planned or x in nod:
            continue
        best = "uw_filter"
        for r in recs:
            if x not in r.get("uw_nets", []):
                continue
            nf = (r.get("net_fail") or {}).get(x)
            s_ = nf if nf else ("group:" + str(r.get("why"))) if not r.get("laid") else ("direct_no_candidate" if r.get("direct") else "other")
            if best == "uw_filter" or depth(s_) > depth(best):
                best = s_
        if best == "uw_filter":
            fl = "dup_or_filter"
            for (pa, pb) in pairs_of.get(x, []):
                na, nb = net_at(pa), net_at(pb)
                if na is None or nb is None or na != nb or na != x:
                    fl = "pad_mismatch"
            best = "uw_filter:" + fl
        step[x] = best
    # net-length accounting
    D = O = 0.0
    a_steps = collections.Counter()
    f_net = dict(pair_laid_mm=0.0, other_pair_mm=0.0, branch_mm=0.0, resid=0.0)
    over = 0.0
    nt = collections.Counter()
    for x in bn:
        if x in nod:
            continue
        d_n, o_n = E.a_len(db.get(x, [])), E.a_len(ob.get(x, []))
        D += d_n; O += o_n
        ls, ov = max(d_n - o_n, 0), max(o_n - d_n, 0)
        over += ov
        if x not in planned:
            a_steps[step[x]] += ls; nt["a"] += ls
        elif npads[x] > 2:
            nt["f"] += ls
            segs = db[x]
            ps = pairs_of.get(x, [])
            laid = None
            for (pa, pb) in ps:
                for l in lanes[x]:
                    p0, p1 = l["pts"][0], l["pts"][-1]
                    for u, v in ((pa, pb), (pb, pa)):
                        if math.hypot(u[0] - p0[0], u[1] - p0[1]) < 0.6 and math.hypot(v[0] - p1[0], v[1] - p1[1]) < 0.6:
                            laid = (pa, pb)
            sets = [path_segs(segs, dvias[x], pa, pb) for (pa, pb) in ps]
            lset = set()
            for (pp, st) in zip(ps, sets):
                if pp == laid and st:
                    lset = st
            oset = set().union(*[st for pp, st in zip(ps, sets) if st and pp != laid]) - lset if sets else set()
            A = E.a_len([segs[i] for i in oset]); Lm = E.a_len([segs[i] for i in lset])
            B = max(d_n - Lm - A, 0)
            tot_ = A + B
            sc = min(1.0, ls / tot_) if tot_ else 0
            f_net["other_pair_mm"] += A * sc; f_net["branch_mm"] += B * sc; f_net["resid"] += ls - tot_ * sc
            f_net["pair_laid_mm"] += 0.0
    # side-by-side
    des_all = kept = 0.0
    sa = collections.Counter(); sf = collections.Counter(); sb_other = collections.Counter()
    for bd in bundles:
        nets = bd["nets"]
        pp = min(bd["pitch_a"], bd["pitch_b"])
        prs = []
        for i in range(len(nets) - 1):
            n1, n2 = nets[i], nets[i + 1]
            d_p = sum(s[3] for s in E.samples(db.get(n1), db.get(n2), pp))
            o_p = a._side_by_side(ob.get(n1), ob.get(n2), pitch=pp)
            prs.append((n1, n2, d_p, o_p))
        sd, so = sum(p[2] for p in prs), sum(p[3] for p in prs)
        loss = sd - min(sd, so)
        kept += sd - loss; des_all += sd
        defs = [max(p[2] - p[3], 0.0) for p in prs]
        sdef = sum(defs)
        if loss <= 0 or sdef <= 0:
            continue
        for (n1, n2, d_p, o_p), df in zip(prs, defs):
            if df <= 0:
                continue
            df *= loss / sdef
            if n1 not in planned or n2 not in planned:
                x = n1 if n1 not in planned else n2
                sa[step.get(x, "no_copper")] += df
            elif npads[n1] > 2 or npads[n2] > 2:
                m_ = n1 if npads[n1] > 2 else n2
                o_ = n2 if m_ == n1 else n1
                segs = db.get(m_, [])
                sm = samples_idx(segs, db.get(o_, []), pp)
                ps = pairs_of.get(m_, [])
                laid = None
                matched = set()
                for (pa, pb) in ps:
                    for l in lanes[m_]:
                        p0, p1 = l["pts"][0], l["pts"][-1]
                        for u, v in ((pa, pb), (pb, pa)):
                            if math.hypot(u[0] - p0[0], u[1] - p0[1]) < 0.6 and math.hypot(v[0] - p1[0], v[1] - p1[1]) < 0.6:
                                laid = (pa, pb)
                                matched.add((pa, pb))
                sets = [path_segs(segs, dvias[m_], pa, pb) for (pa, pb) in ps]
                lset = set()
                for (q, st) in zip(ps, sets):
                    if q == laid and st:
                        lset = st
                oset = set().union(*[st for q, st in zip(ps, sets) if st and q != laid]) - lset if sets else set()
                tm = sum(s[3] for s in sm)
                if tm <= 0:
                    sf["no_samples"] += df; continue
                cat = collections.Counter()
                for s in sm:
                    cat["pair_laid" if s[4] in lset else "other_pair" if s[4] in oset else "branch"] += s[3]
                for k_, v_ in cat.items():
                    sf[k_] += df * v_ / tm
                if os.environ.get("E346_OPDBG"):
                    ex_ = set().union(*[st for q, st in zip(ps, sets) if st and q in matched and q != laid]) - lset if matched else set()
                    with open(OUT / "otherpair_P2.jsonl", "a") as fo_:
                        fo_.write(json.dumps(dict(board=n, net=m_, npairs=len(ps), laid_pairs=len(matched), other_pair_mm=df * cat["other_pair"] / tm,
                                                  other_laid_mm=df * sum(s[3] for s in sm if s[4] in ex_) / tm)) + "\n")
            else:
                sb_other["not_f_not_a"] += df
    return dict(des=des_all, kept=kept, D=D, O=O, over=over, nt=dict(nt), a_steps=dict(a_steps), f_net=f_net,
                sa=dict(sa), sf=dict(sf), sb_other=dict(sb_other), n_nod=len(nod))


def main():
    names = sys.argv[1:] or sorted({json.loads(l)["board"] for l in open(OUT / "lay/rows.jsonl")})
    rows, T = [], collections.defaultdict(float)
    sa, sf, an = collections.Counter(), collections.Counter(), collections.Counter()
    fn = collections.Counter(); sbo = collections.Counter()
    covs, lines = [], []
    for n in names:
        try:
            r = board(n)
        except Exception as ex:
            lines.append("%-40s ERR %s" % (n[:40], repr(ex)[:80])); continue
        rows.append(dict(board=n, **r))
        for k in ("des", "kept", "D", "O", "over"):
            T[k] += r[k]
        for k, v in r["a_steps"].items(): an[k] += v
        for k, v in r["sa"].items(): sa[k] += v
        for k, v in r["sf"].items(): sf[k] += v
        for k, v in r["f_net"].items(): fn[k] += v
        for k, v in r["sb_other"].items(): sbo[k] += v
        T["nt_a"] += r["nt"].get("a", 0); T["nt_f"] += r["nt"].get("f", 0)
        if r["D"]:
            covs.append(r["O"] / r["D"])
        lines.append("%-40s des %7.1f kept %7.1f | D %6.0f O %6.0f cov %.2f | a %s" % (n[:40], r["des"], r["kept"], r["D"], r["O"], r["O"] / r["D"] if r["D"] else 0,
                     {k: round(v) for k, v in sorted(r["a_steps"].items(), key=lambda kv: -kv[1])[:3]}))
    ds = T["des"]
    lines.append("FIXED MEASURE (nets without designer copper skipped): boards %d with copper %d" % (len(names), len(covs)))
    lines.append("side-by-side pooled kept %.0f / des %.0f = %.3f | net-length D %.0f O %.0f pooled cov %.3f mean cov %.3f" % (T["kept"], ds, T["kept"] / ds, T["D"], T["O"], T["O"] / T["D"], sum(covs) / len(covs)))
    lines.append("NET-LENGTH bucket a %.0f (%.1f%% of D) by first-dropping step (mm): " % (T["nt_a"], 100 * T["nt_a"] / T["D"]) + json.dumps({k: round(v) for k, v in an.most_common()}))
    lines.append("   a steps sum %.0f vs bucket a %.0f" % (sum(an.values()), T["nt_a"]))
    lines.append("SIDE-BY-SIDE bucket a %.0f (%.1f%% of des) by step (mm): " % (sum(sa.values()), 100 * sum(sa.values()) / ds) + json.dumps({k: round(v) for k, v in sa.most_common()}))
    lines.append("NET-LENGTH bucket f %.0f (%.1f%% of D): other bundle pin pairs of the net not laid %.0f | other branches %.0f | residual (laid pair shorter/longer) %.0f" % (T["nt_f"], 100 * T["nt_f"] / T["D"], fn["other_pair_mm"], fn["branch_mm"], fn["resid"]))
    lines.append("SIDE-BY-SIDE bucket f %.0f (%.1f%% of des) by where the designer's side-by-side sits: " % (sum(sf.values()), 100 * sum(sf.values()) / ds) + json.dumps({k: round(v) for k, v in sf.most_common()}))
    lines.append("side-by-side loss in neither a nor f: %.0f; total loss %.0f = des-kept %.0f" % (sum(sbo.values()), sum(sa.values()) + sum(sf.values()) + sum(sbo.values()), ds - T["kept"]))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / ("table%s.txt" % SUF)).write_text("\n".join(lines) + "\n")
    (OUT / ("rows%s.jsonl" % SUF)).write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    print("\n".join(lines[-9:]))


if __name__ == "__main__":
    main()
