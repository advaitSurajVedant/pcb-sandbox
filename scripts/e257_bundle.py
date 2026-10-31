"""E257 step 5 part B: replace whole bundles at once, after v40. Informational.
Per bundle with A loss: leader stays; ALL followers' v40 copper stripped together; lanes cut on that stripped board
(offset k*pitch from the leader chain); followers laid k=1,2,.. each with grid-searched joins on the board holding the
leader + already laid followers (a follower that fails gets its v40 copper back for the later ones). Bundle accepted only
if its once-counted kept mm rises; then one global DRC loop drops whole bundles with new errors.
usage: uv run python scripts/e257_bundle.py <board> -> runs/builder/e257/s5_<board>.json, <board>_e257c.kicad_pcb"""
import json, sys, time
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import e257_replace as er  # noqa
from e257_blockers import chain  # noqa

mf, ap, sn, ce, e5 = er.mf, er.ap, er.sn, er.ce, er.e5


def main(name):
    t0 = time.time()
    P = er.plan(name)
    b, bundles, owner, res = P["b"], P["bundles"], P["owner"], P["res"]
    rules = ap.board_rules(str(P["inp"]), routed=b)
    clr = rules["clearance"] + 0.01
    nl = len(b["layers"])
    name2i = {n: i for i, n in enumerate(b["nets"]) if n}
    nm = {nm_: i for i, nm_ in enumerate(b["nets"])}
    cur_tracks = list(b["tracks"])
    accepted = {}   # bundle idx -> dict(foll=set(net idx), lines=[], uuids=[], laid=set)
    why, st = Counter(), Counter()
    tmp = er.OUT / (name + "_c_cur.kicad_pcb")
    order = sorted(range(len(bundles)), key=lambda i: -res["rows"][i]["A"])
    for bi in order:
        if res["rows"][bi]["A"] <= 0:
            continue
        bd = bundles[bi]
        nets = [n for n in bd["nets"] if owner[n] == bi]
        sb = ap._segs_by_net({"tracks": cur_tracks, "nets": b["nets"]})
        lens = {n: sum(((s[2] - s[0]) ** 2 + (s[3] - s[1]) ** 2) ** .5 for s in sb.get(n, [])) for n in nets}
        if not nets or max(lens.values()) < 1:
            continue
        lead = max(nets, key=lambda n: lens[n])
        li_ = nets.index(lead)
        ia = bd["nets"].index(lead)
        ea = bd["ends_a"][min(ia, len(bd["ends_a"]) - 1)]
        eb = bd["ends_b"][min(ia, len(bd["ends_b"]) - 1)]
        ax, ay = eb[0] - ea[0], eb[1] - ea[1]
        pp = min(bd["pitch_a"], bd["pitch_b"])
        fnames = [n for n in nets if n != lead and name2i.get(n) is not None]
        foll = {name2i[n] for n in fnames}
        # lanes on the board with ALL followers stripped
        idx = sn.Index([t for t in cur_tracks if t[6] not in foll], [v for v in b["vias"] if v[4] not in foll],
                       b["pads"], b["nets"], nl, b["edges"])
        jobs = []
        for fol in sorted(fnames, key=lambda n: abs(nets.index(n) - li_)):
            k = abs(nets.index(fol) - li_)
            fi = bd["nets"].index(fol)
            fn = name2i[fol]
            if fi >= len(bd["ends_a"]) or fi >= len(bd["ends_b"]):
                continue
            fa, fb = bd["ends_a"][fi], bd["ends_b"][fi]
            side = 1.0 if (ax * (fa[1] - ea[1]) - ay * (fa[0] - ea[0])) > 0 else -1.0
            w = rules["widths"].get(fol, rules["default_width"])
            off = k * (w + clr - 0.01)
            if sn.follower_path(b, fn, (fa, fb)) is None:
                why["not separable"] += 1
                continue
            runs = []
            for layer in sorted(set(s[5] for s in sb[lead])):
                chn = ce.walk([s for s in sb[lead] if s[5] == layer], ea)
                for r in sn.lane_runs(chn, off, side, idx, fol, w / 2, clr, layer):
                    L = sum(er.dist(r[i], r[i + 1]) for i in range(len(r) - 1))
                    if L >= er.MINRUN:
                        runs.append((layer, r, L))
            if not runs:
                why["no free lane run"] += 1
                continue
            jobs.append(dict(fol=fol, fn=fn, fa=fa, fb=fb, w=w, runs=runs))
        if not jobs:
            continue
        st["bundles_tried"] += 1
        base_lines = [l for a in accepted.values() for l in a["lines"]]
        base_drop = {n for a in accepted.values() for n in a["laid"]}
        strip = set(foll)
        laid = {}
        for j in jobs:
            fn, w = j["fn"], round(j["w"], 3)
            st["followers"] += 1
            er.emit(P["rt"], tmp, base_drop | strip, base_lines + [l for x in laid.values() for l in x["lines"]])
            F = mf.Finisher(tmp, P["inp"])
            k = F.idx[b["nets"][fn]]
            pa = ap._pad_at(F.pads_of.get(k, ()), *j["fa"])
            pb = ap._pad_at(F.pads_of.get(k, ()), *j["fb"])
            if pa is None or pb is None:
                why["pin not found"] += 1
                strip.discard(fn)
                continue
            F.grid(w)
            ordered = er.order_runs(j["runs"], j["fa"], j["fb"])
            segs, vias, cur, ok_ = [], [], ("pad", pa), True
            for li, (layer, pts) in enumerate(ordered):
                nxt = ("pt", layer, pts[0][0], pts[0][1])
                r = er.hop(F, k, w, cur, nxt, "", None)
                if r is None:
                    why["join fail " + ("pin->run" if li == 0 else "run->run")] += 1
                    ok_ = False
                    break
                segs += r["segs"]
                vias += r["vias"]
                for a_, c_ in zip(pts, pts[1:]):
                    segs.append((layer, a_[0], a_[1], c_[0], c_[1]))
                cur = ("pt", layer, pts[-1][0], pts[-1][1])
            if ok_:
                r = er.hop(F, k, w, cur, ("pad", pb), "", None)
                if r is None:
                    why["join fail run->pin"] += 1
                    ok_ = False
                else:
                    segs += r["segs"]
                    vias += r["vias"]
            if not ok_:
                strip.discard(fn)   # v40 copper comes back for the later followers
                continue
            ls, uu = mf.lines_for(F, nm, b["nets"][fn], dict(segs=segs, vias=vias, w=w))
            newt = [[s[1], s[2], s[3], s[4], w, s[0], b["nets"][fn] and fn] for s in segs
                    if er.dist((s[1], s[2]), (s[3], s[4])) > 1e-6]
            laid[fn] = dict(lines=ls, uuids=uu, nvia=len(vias), newt=newt)
        if not laid:
            continue
        trial = [t for t in cur_tracks if t[6] not in laid] + [t for x in laid.values() for t in x["newt"]]
        before = sn.kept_bundle(ap._segs_by_net({"tracks": cur_tracks, "nets": b["nets"]}), nets, owner, bi, pp)
        after = sn.kept_bundle(ap._segs_by_net({"tracks": trial, "nets": b["nets"]}), nets, owner, bi, pp)
        if after <= before + 0.05:
            why["bundle kept-not-up"] += 1
            continue
        cur_tracks = trial
        accepted[bi] = dict(laid=set(laid), lines=[l for x in laid.values() for l in x["lines"]],
                            uuids=[u for x in laid.values() for u in x["uuids"]], nvia=sum(x["nvia"] for x in laid.values()),
                            nlaid=len(laid), gain=after - before)
        st["bundles_pre_drc"] += 1
        print(bi, "laid", len(laid), "of", len(jobs), "gain %.0f" % (after - before), flush=True)
    from router.fr_keepout import last_pass  # noqa
    before, _, bt0 = last_pass._score(P["rt"], P["inp"])
    cand = er.OUT / (name + "_e257c.kicad_pcb")
    keep = dict(accepted)
    rounds = []
    for rnd in range(6):
        er.emit(P["rt"], cand, {n for a in keep.values() for n in a["laid"]}, [l for a in keep.values() for l in a["lines"]])
        after, report, bt1 = last_pass._score(cand, P["inp"])
        new_types = sorted(t for t, n in bt1.items() if n > bt0.get(t, 0))
        bad = mf.bad_uuids(report)
        drop = [i for i, a in keep.items() if any(u in bad for u in a["uuids"])]
        rounds.append(dict(bundles=len(keep), after=list(after), new_types=new_types, dropped=len(drop)))
        if (after[0] <= before[0] and after[2] <= before[2] and not new_types) or not drop:
            break
        for i in drop:
            keep.pop(i)
            why["DRC: bundle dropped"] += 1
    er.emit(P["rt"], cand, {n for a in keep.values() for n in a["laid"]}, [l for a in keep.values() for l in a["lines"]])
    after, _, bt1 = last_pass._score(cand, P["inp"])
    new_types = sorted(t for t, n in bt1.items() if n > bt0.get(t, 0))
    k0, k1 = e5.run(name), e5.run(name, rt_override=cand)
    s0 = lambda r: sum(x["K"] for x in r["rows"])
    opens0 = len(ap.ratsnest(ap.parse_board(P["rt"]), max_pads=5000))
    opens1 = len(ap.ratsnest(ap.parse_board(cand), max_pads=5000))
    row = dict(board=name, bundles_tried=st["bundles_tried"], bundles_kept=len(keep), followers_tried=st["followers"],
               followers_laid=sum(a["nlaid"] for a in keep.values()), vias=sum(a["nvia"] for a in keep.values()),
               why=dict(why), kept0=round(s0(k0)), kept1=round(s0(k1)), opens0=opens0, opens1=opens1,
               drc_before=list(before), drc_after=list(after), new_types=new_types, rounds=rounds, s=round(time.time() - t0))
    (er.OUT / ("s5_" + name + ".json")).write_text(json.dumps(row, default=str))
    print(json.dumps(row, default=str)[:900])


main(sys.argv[1])
