p = "router/core/spine.py"
s = open(p).read()
new = '''
LEGAL_LOG = []
TIGHT = W + CLR - 0.02            # E246: two lanes of different buses closer than this (centre to centre) clash


def plan_conflicts(bd, order):
    """E246: sampled (0.05 mm) lanes of different buses on one layer closer than TIGHT.
    -> (n_by_kind {kind: segment pairs}, rows [(owner_bus_to_replan|None, kind, x, y, layer, bus_a, bus_b)])"""
    from scipy.spatial import cKDTree
    pts, meta = [[], []], [[], []]
    for k, w in enumerate(bd):
        dp = w.get("dpts")
        if not dp:
            continue
        gk = w["bundle"] if w["bundle"] is not None else ("s", k)
        a0, a1 = w.get("lane_idx") or [0, len(dp)]
        for i, (u, v) in enumerate(zip(dp, dp[1:])):
            if u[:2] == v[:2]:
                continue
            kind = "spine" if (i >= a0 and i + 1 <= a1 - 1) else "leg"
            m = max(int(math.dist(u[:2], v[:2]) / 0.05), 1)
            for q in range(m + 1):
                pts[int(u[2])].append((u[0] + (v[0] - u[0]) * q / m, u[1] + (v[1] - u[1]) * q / m))
                meta[int(u[2])].append((gk, kind, (k, i)))
    cnt, rows, seen = {}, [], set()
    for li in (0, 1):
        if len(pts[li]) < 2:
            continue
        T = cKDTree(np.array(pts[li]))
        for a, c in T.query_pairs(TIGHT):
            ga, ka, sa = meta[li][a]
            gb, kb, sb = meta[li][c]
            if ga == gb:
                continue
            key = (li,) + tuple(sorted((sa, sb)))
            if key in seen:
                continue
            seen.add(key)
            kk = "-".join(sorted((ka, kb)))
            if kk == "leg-leg":
                owner = None
            elif kk == "leg-spine":
                owner = ga if ka == "spine" else gb
            else:
                owner = ga if order.index(ga) > order.index(gb) else gb
            cnt[kk] = cnt.get(kk, 0) + 1
            rows.append((owner, kk, pts[li][a][0], pts[li][a][1], li, ga, gb))
    return cnt, rows


def legal_rounds(groups, bd, plan_group, extra, stamp, x0, y0, nx, ny, report, reps):
    """E246 (PCB_E246_LEGAL=1): check every bus pair's planned lanes; re-plan the bus that owns a clashing spine with all other
    buses' copper (legs and lanes) charged and the clash spots banned; up to 5 rounds, stop when no fewer clashes over two rounds"""
    if os.environ.get("PCB_E246_LEGAL") != "1":
        return
    order = list(groups)
    hist = []
    for rnd in range(6):
        cnt, rows = plan_conflicts(bd, order)
        fixable = sum(v for k_, v in cnt.items() if k_ != "leg-leg")
        LEGAL_LOG.append(dict(round=rnd, by_kind=cnt, fixable=fixable, buses_with_clash=sorted({str(r[0]) for r in rows if r[0] is not None})))
        print("legal round", rnd, cnt, "fixable", fixable, flush=True)
        hist.append(fixable)
        if fixable == 0 or rnd == 5 or (len(hist) >= 3 and hist[-1] >= hist[-3]):
            break
        todo = [g for g in order if any(r[0] == g for r in rows)]
        for gk in todo:
            idxs = groups[gk]
            old = [(bd[k].get("dpts"), bd[k].get("plan"), bd[k].get("lane_idx")) for k in idxs]
            old_rep = reps.get(gk)
            bans = [(r[2], r[3], r[4], 0.6) for r in rows if r[0] == gk]
            extra[0][0][:] = False
            extra[0][1][:] = False
            extra[1][:] = False
            stamp([k for g, ix in groups.items() if g != gk for k in ix])
            plan_group(gk, idxs, bans)
            if bd[idxs[0]].get("dpts") is None:
                for k, (d_, p_, l_) in zip(idxs, old):
                    bd[k]["dpts"], bd[k]["plan"] = d_, p_
                    if l_ is not None:
                        bd[k]["lane_idx"] = l_
                reps[gk] = old_rep
                LEGAL_LOG[-1].setdefault("no_legal_plan", []).append(str(gk))
    report[:] = [reps[g] for g in groups if g in reps]

'''
s = s.replace("\ndef run(inp, planf, out):", new + "\ndef run(inp, planf, out):", 1)
s = s.replace("    (Path(out) / \"spine_report.json\")", "    (Path(out) / \"legal_log.json\").write_text(json.dumps(LEGAL_LOG, indent=0, default=str))\n    (Path(out) / \"spine_report.json\")", 1)
open(p, "w").write(s)
