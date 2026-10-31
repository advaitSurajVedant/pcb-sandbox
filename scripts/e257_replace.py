"""E257 step 3 (arm S2): replace each follower wire by its copy lane plus grid-searched joins, after v40. Informational.
Per bundle with A loss: leader = longest v40 copper; follower lane = leader chain offset by k*pitch (free runs only, via
e257_snap.lane_runs). The follower's own v40 copper (2-pin simple chains only) is stripped from the board; pin -> run ->
run -> pin hops are searched with the two-layer grid A* of router/learn/viaspot/maze_finisher.Finisher (vias allowed, own
width). A wire is kept only if complete and the bundle's once-counted kept mm rises, else its v40 copper stays. Then one
DRC; wires with new errors are dropped (old copper back), until no new errors.
usage: uv run python scripts/e257_replace.py <board-name>   -> runs/builder/e257/s3_<board>.json, <board>_e257b.kicad_pcb"""
import json, math, re, shutil, sys, time, uuid
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
import e255_split as e5  # noqa: E402
import e257_ceiling as ce  # noqa: E402
import e257_snap as sn  # noqa: E402
from router.learn.viaspot import maze_finisher as mf  # noqa: E402

ap = e5.ap
OUT = ROOT / "runs/builder/e257"
MINRUN = 1.0


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def plan(name):
    d = e5.RUN / name / "s0"
    inp, rt = d / "input.kicad_pcb", d / "routed.kicad_pcb"
    bi_ = ap.parse_board(inp)
    bundles = ap.find_bundles(bi_, str(inp), ap.ratsnest(bi_, max_pads=5000))
    b = ap.parse_board(rt)
    rules = ap.board_rules(str(inp), routed=b)
    clr = rules["clearance"] + 0.01
    nl = len(b["layers"])
    res = e5.run(name)
    owner = {}
    for i, bd in enumerate(bundles):
        for n in bd["nets"]:
            owner.setdefault(n, i)
    name2i = {n: i for i, n in enumerate(b["nets"]) if n}
    idx = sn.Index(b["tracks"], b["vias"], b["pads"], b["nets"], nl, b["edges"])
    jobs, rej = [], Counter()
    order = sorted(range(len(bundles)), key=lambda i: -res["rows"][i]["A"])
    for bi in order:
        bd = bundles[bi]
        if res["rows"][bi]["A"] <= 0:
            continue
        nets = [n for n in bd["nets"] if owner[n] == bi]
        sb = ap._segs_by_net(b)
        lens = {n: sum(math.hypot(s[2] - s[0], s[3] - s[1]) for s in sb.get(n, [])) for n in nets}
        if not nets or max(lens.values()) < 1:
            continue
        lead = max(nets, key=lambda n: lens[n])
        li_ = nets.index(lead)
        ia = bd["nets"].index(lead)
        ea = bd["ends_a"][min(ia, len(bd["ends_a"]) - 1)]
        eb = bd["ends_b"][min(ia, len(bd["ends_b"]) - 1)]
        ax, ay = eb[0] - ea[0], eb[1] - ea[1]
        pp = min(bd["pitch_a"], bd["pitch_b"])
        for fol in sorted((n for n in nets if n != lead), key=lambda n: abs(nets.index(n) - li_)):
            k = abs(nets.index(fol) - li_)
            fi = bd["nets"].index(fol)
            fn = name2i.get(fol)
            if fn is None or fi >= len(bd["ends_a"]) or fi >= len(bd["ends_b"]):
                continue
            fa, fb = bd["ends_a"][fi], bd["ends_b"][fi]
            side = 1.0 if (ax * (fa[1] - ea[1]) - ay * (fa[0] - ea[0])) > 0 else -1.0
            w = rules["widths"].get(fol, rules["default_width"])
            off = k * (w + clr - 0.01)
            path = sn.follower_path(b, fn, (fa, fb))
            if path is None:
                rej["not separable (not a simple 2-pin chain)"] += 1
                continue
            runs = []
            for layer in sorted(set(s[5] for s in sb[lead])):
                chain = ce.walk([s for s in sb[lead] if s[5] == layer], ea)
                for r in sn.lane_runs(chain, off, side, idx, fol, w / 2, clr, layer):
                    L = sum(dist(r[i], r[i + 1]) for i in range(len(r) - 1))
                    if L >= MINRUN:
                        runs.append((layer, r, L))
            if not runs:
                rej["no free lane run"] += 1
                continue
            jobs.append(dict(bi=bi, fol=fol, fn=fn, fa=fa, fb=fb, w=w, runs=runs, nets=nets, pp=pp, k=k))
    return dict(d=d, inp=inp, rt=rt, b=b, bundles=bundles, owner=owner, jobs=jobs, rej=rej, res=res)


def blocks(text):
    pat = re.compile(r"\n\t\((segment|via)\n|\n\t\((segment|via) ")
    pos = 0
    for m in pat.finditer(text):
        if m.start() < pos:
            continue
        e = text.index("\n\t)", m.end()) + 3 if m.group(1) else text.index("\n", text.index(")\n", m.end()))
        yield m.group(1) or m.group(2), m.start(), e
        pos = e


def emit(src, dst, drop_nets, add_lines):
    text = Path(src).read_text()
    # handle one-line and multi-line blocks: walk lines of the form "\t(segment" / "\t(via"
    out, i = [], 0
    lines = text.split("\n")
    n = len(lines)
    while i < n:
        ln = lines[i]
        if re.match(r"\t\((segment|via)\b", ln):
            j = i
            if ln.rstrip().endswith(")") and ln.count("(") == ln.count(")"):
                blk = [ln]
            else:
                blk = [ln]
                while lines[j] != "\t)":
                    j += 1
                    blk.append(lines[j])
            m = re.search(r"\(net (\d+)\)", "\n".join(blk))
            if m and int(m.group(1)) in drop_nets:
                i = j + 1
                continue
            out += blk
            i = j + 1
            continue
        out.append(ln)
        i += 1
    t = "\n".join(out).rstrip()
    assert t.endswith(")")
    t = t[:-1].rstrip("\n") + "\n" + "".join(add_lines) + ")\n"
    Path(dst).write_text(t)
    for ext in (".kicad_pro", ".kicad_dru"):
        if Path(src).with_suffix(ext).exists():
            shutil.copyfile(Path(src).with_suffix(ext), Path(dst).with_suffix(ext))


def hop(F, k, w, a, b, rej_key, ctx):
    """grid search from endpoint a to endpoint b. a/b = ("pad", padrow) or ("pt", layer, x, y). Returns res or None."""
    gr = F.grid(w)
    def cells(e):
        if e[0] == "pad":
            return F._cells(gr, e[1], k)
        L, x, y = e[1], e[2], e[3]
        gy, gx = gr.cell(x, y)
        for r in range(0, 4):
            hit = []
            for dy in range(-r, r + 1):
                for dx in range(-r, r + 1):
                    if max(abs(dy), abs(dx)) == r and 0 <= gy + dy < gr.H and 0 <= gx + dx < gr.W \
                            and gr.full[L][gy + dy, gx + dx] in (0, k):
                        hit.append((L, gy + dy, gx + dx))
            if hit:
                return set(hit[:1])
        return set()
    sa, sb = cells(a), cells(b)
    if not sa or not sb:
        return None
    pa = a[1] if a[0] == "pad" else (a[2], a[3])
    pb = b[1] if b[0] == "pad" else (b[2], b[3])
    for m in mf.MARGINS:
        x0, x1 = min(pa[0], pb[0]) - m, max(pa[0], pb[0]) + m
        y0, y1 = min(pa[1], pb[1]) - m, max(pa[1], pb[1]) + m
        cy0, cx0 = gr.cell(x0, y0)
        cy1, cx1 = gr.cell(x1, y1)
        cy0, cy1, cx0, cx1 = max(0, min(cy0, cy1)), min(gr.H, max(cy0, cy1) + 1), max(0, min(cx0, cx1)), min(gr.W, max(cx0, cx1) + 1)
        ok = [((gr.full[L][cy0:cy1, cx0:cx1] == 0) | (gr.full[L][cy0:cy1, cx0:cx1] == k)).tolist() for L in range(F.nl)]
        vok = ((gr.vfull[cy0:cy1, cx0:cx1] == 0) | (gr.vfull[cy0:cy1, cx0:cx1] == k)).tolist()
        loc = lambda cs: {(L, y - cy0, x - cx0) for L, y, x in cs if cy0 <= y < cy1 and cx0 <= x < cx1}
        st, gl = loc(sa), loc(sb)
        if not st or not gl:
            continue
        path = mf.astar(ok, vok, F.nl, st, gl, mf.VIA_COST)
        if path:
            return F._convert(gr, path, cy0, cx0, pa, pb, w)
    return None


def order_runs(runs, fa, fb):
    """greedy chain from pin a: next run = the one whose nearer end is closest to the current point; oriented that way."""
    left, cur, out = list(runs), fa, []
    while left:
        best = None
        for r in left:
            for rev in (False, True):
                p = r[1][-1] if rev else r[1][0]
                dd = dist(cur, p)
                if best is None or dd < best[0]:
                    best = (dd, r, rev)
        _, r, rev = best
        left.remove(r)
        pts = r[1][::-1] if rev else r[1]
        out.append((r[0], pts))
        cur = pts[-1]
    return out


def main(name):
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    P = plan(name)
    b, jobs, res = P["b"], P["jobs"], P["res"]
    rej = P["rej"]
    print(name, "jobs", len(jobs), "plan %.0fs" % (time.time() - t0), flush=True)
    strip = OUT / f"{name}_strip.kicad_pcb"
    emit(P["rt"], strip, {j["fn"] for j in jobs}, [])
    nl = len(b["layers"])
    names = b["layers"]
    owner = P["owner"]
    old = {j["fn"]: ([t for t in b["tracks"] if t[6] == j["fn"]], [v for v in b["vias"] if v[4] == j["fn"]]) for j in jobs}
    cur_tracks = [t for t in b["tracks"]]
    st = Counter()
    laid = {}   # fn -> dict(lines, uuids, tracks, nvia)
    why = Counter()
    for j in jobs:
        st["tried"] += 1
        fn, w = j["fn"], round(j["w"], 3)
        tmp = OUT / f"{name}_cur.kicad_pcb"
        emit(P["rt"], tmp, set(laid) | {fn}, [l for x in laid.values() for l in x["lines"]])
        F = mf.Finisher(tmp, P["inp"])
        pads_of = F.pads_of
        k = F.idx[b["nets"][fn]]
        pa = ap._pad_at(pads_of.get(k, ()), *j["fa"])
        pb = ap._pad_at(pads_of.get(k, ()), *j["fb"])
        if pa is None or pb is None:
            why["pin not found"] += 1
            continue
        F.grid(w)
        ordered = order_runs(j["runs"], j["fa"], j["fb"])
        segs, vias, cur, ok_ = [], [], ("pad", pa), True
        idx2 = None
        for li, (layer, pts) in enumerate(ordered):
            nxt = ("pt", layer, pts[0][0], pts[0][1])
            if dist((cur[1][0], cur[1][1]) if cur[0] == "pad" else (cur[2], cur[3]), pts[0]) > 0.05 or cur[0] == "pad":
                r = hop(F, k, w, cur, nxt, "", None)
                if r is None:
                    why[f"search failed: join {'pin->run' if li == 0 else 'run->run'}"] += 1
                    ok_ = False
                    break
                segs += r["segs"]
                vias += r["vias"]
            for a_, c_ in zip(pts, pts[1:]):
                segs.append((layer, a_[0], a_[1], c_[0], c_[1]))
            cur = ("pt", layer, pts[-1][0], pts[-1][1])
        if ok_:
            r = hop(F, k, w, cur, ("pad", pb), "", None)
            if r is None:
                why["search failed: join run->pin"] += 1
                ok_ = False
            else:
                segs += r["segs"]
                vias += r["vias"]
        if ok_:
            newt = [[s[1], s[2], s[3], s[4], w, s[0], fn] for s in segs if dist((s[1], s[2]), (s[3], s[4])) > 1e-6]
            trial = [t for t in cur_tracks if t[6] != fn] + newt
            sb0 = ap._segs_by_net({"tracks": cur_tracks, "nets": b["nets"]})
            sb1 = ap._segs_by_net({"tracks": trial, "nets": b["nets"]})
            before = sn.kept_bundle(sb0, j["nets"], owner, j["bi"], j["pp"])
            after = sn.kept_bundle(sb1, j["nets"], owner, j["bi"], j["pp"])
            if after <= before + 0.05:
                why["kept-not-up"] += 1
                ok_ = False
            else:
                cur_tracks = trial
                ls, uu = mf.lines_for(F, {nm: i for i, nm in enumerate(b["nets"])}, b["nets"][fn], dict(segs=segs, vias=vias, w=w))
                laid[fn] = dict(lines=ls, uuids=uu, nvia=len(vias), gain=after - before)
                st["accepted_pre_drc"] += 1
    print("laid", len(laid), "of", len(jobs), "%.0fs" % (time.time() - t0), flush=True)
    # DRC loop
    from router.fr_keepout import last_pass  # noqa
    before, _, bt0 = last_pass._score(P["rt"], P["inp"])
    cand = OUT / f"{name}_e257b.kicad_pcb"
    keep = dict(laid)
    drc_rounds = []
    for rnd in range(5):
        emit(P["rt"], cand, set(keep), [l for x in keep.values() for l in x["lines"]])
        after, report, bt1 = last_pass._score(cand, P["inp"])
        new_types = sorted(t for t, n in bt1.items() if n > bt0.get(t, 0))
        bad = mf.bad_uuids(report)
        drop = [fn for fn, x in keep.items() if any(u in bad for u in x["uuids"])]
        drc_rounds.append(dict(laid=len(keep), after=list(after), new_types=new_types, dropped=len(drop)))
        print(drc_rounds[-1], flush=True)
        if (after[0] <= before[0] and after[2] <= before[2] and not new_types) or not drop:
            break
        for fn in drop:
            keep.pop(fn)
            why["DRC: new error"] += 1
    emit(P["rt"], cand, set(keep), [l for x in keep.values() for l in x["lines"]])
    after, _, bt1 = last_pass._score(cand, P["inp"])
    new_types = sorted(t for t, n in bt1.items() if n > bt0.get(t, 0))
    k0, k1 = e5.run(name), e5.run(name, rt_override=cand)
    s0 = lambda r: sum(x["K"] for x in r["rows"])
    opens0 = len(ap.ratsnest(ap.parse_board(P["rt"]), max_pads=5000))
    opens1 = len(ap.ratsnest(ap.parse_board(cand), max_pads=5000))
    row = dict(board=name, followers=len(jobs), accepted=len(keep), vias=sum(x["nvia"] for x in keep.values()),
               rejected=dict(why), skipped=dict(rej), kept0=round(s0(k0)), kept1=round(s0(k1)), opens0=opens0, opens1=opens1,
               drc_before=list(before), drc_after=list(after), new_types=new_types, rounds=drc_rounds, s=round(time.time() - t0))
    (OUT / f"s3_{name}.json").write_text(json.dumps(row, default=str))
    print(json.dumps(row, default=str)[:900])


if __name__ == "__main__":
    main(sys.argv[1])
