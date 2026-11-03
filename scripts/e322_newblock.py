        res = {}
        LT = [x for x in (("B.Cu", pcbnew.B_Cu), ("F.Cu", pcbnew.F_Cu)) if x[0] in LAYERS]
        for grp in ([LT] if PERWIRE else [[x] for x in LT]):
            lname = "+".join(g_[0] for g_ in grp)
            LY = []
            for (ln_, lid) in grp:
                cover = np.zeros((H, W), np.int16)
                padcov = {}
                for p in pads:
                    if not p.IsOnLayer(lid):
                        continue
                    bb = p.GetBoundingBox()
                    # cells whose centre lies strictly inside the inflated pad box
                    j0 = int(math.ceil((tomm(bb.GetLeft()) - mpad - wx0) / G + 1e-6)); j1 = int(math.floor((tomm(bb.GetRight()) + mpad - wx0) / G - 1e-6))
                    i0 = int(math.ceil((tomm(bb.GetTop()) - mpad - wy0) / G + 1e-6)); i1 = int(math.floor((tomm(bb.GetBottom()) + mpad - wy0) / G - 1e-6))
                    i0, j0, i1, j1 = max(i0, 0), max(j0, 0), min(i1, H - 1), min(j1, W - 1)
                    if i0 > i1 or j0 > j1:
                        continue
                    cover[i0:i1 + 1, j0:j1 + 1] += 1
                    padcov.setdefault(p.GetNetCode(), []).append((i0, j0, i1, j1))
                rule = np.zeros((H, W), bool)
                for z, bx in rules:
                    if z.GetLayerSet().Contains(lid):
                        i0, j0 = cell(bx[0], bx[1]); i1, j1 = cell(bx[2], bx[3])
                        rule[max(i0, 0):max(i1 + 1, 0), max(j0, 0):max(j1 + 1, 0)] = True
                laid = np.zeros((H, W), bool)     # inflated copper of nets laid before
                if PLACED[lid]:   # copper of earlier chains on this layer
                    pp = np.array(PLACED[lid])
                    ii = np.rint((pp[:, 1] - wy0) / G).astype(int); jj = np.rint((pp[:, 0] - wx0) / G).astype(int)
                    ok_ = (ii >= -20) & (ii < H + 20) & (jj >= -20) & (jj < W + 20)
                    pm = np.zeros((H + 40, W + 40), bool)
                    pm[ii[ok_] + 20, jj[ok_] + 20] = True
                    laid |= binary_dilation(pm, structure=disk(mtrk + 1.0))[20:H + 20, 20:W + 20]
                LY.append(dict(lid=lid, cover=cover, padcov=padcov, rule=rule, laid=laid))
            NL = len(LY)
            # E322: negotiated congestion (PathFinder), per layer grids. Every pass re-lays every net of the chain; a cell inside
            # another net's inflated copper costs pf*count more (pf grows each pass) plus a history cost for cells that stayed shared.
            # E322 s2 (PERWIRE): each pin joins the net's copper on whichever of its layers is cheaper; no vias (a pin joins a layer only
            # if its pad is on it; through-hole pads seed both layers).
            ordn = sorted(nets, key=lambda n_: float(np.mean([(tomm(p.GetPosition().x) - c0[0]) * nrm[0] + (tomm(p.GetPosition().y) - c0[1]) * nrm[1] for p in nets[n_].values()])))
            nets_ord = ordn[:NMAX]
            blk = {}
            for n_ in nets_ord:
                bl = []
                for ly in LY:
                    own = np.zeros((H, W), np.int16)
                    for (i0, j0, i1, j1) in ly["padcov"].get(n_, []):
                        own[i0:i1 + 1, j0:j1 + 1] += 1
                    bl.append(((ly["cover"] - own) > 0) | edge | ly["rule"] | ly["laid"])
                blk[n_] = bl
            infl = {n_: [np.zeros((H, W), bool) for _ in LY] for n_ in nets_ord}
            cnt = [np.zeros((H, W), np.int16) for _ in LY]
            hist = [np.zeros((H, W), np.float32) for _ in LY]
            dsk = disk(mtrk)

            def lay_net(n_, pf):
                pl = list(nets[n_].values())
                costs = []
                for k in range(NL):
                    cst = (1.0 + pf * cnt[k] + hist[k]).astype(np.float32)   # cnt already has this net's own footprint removed
                    cst[blk[n_][k]] = np.inf
                    costs.append(cst)
                pl.sort(key=lambda p: (tomm(p.GetPosition().x) - c0[0]) * ax[0] + (tomm(p.GetPosition().y) - c0[1]) * ax[1])
                trees = [[] for _ in LY]; masks = [np.zeros((H, W), bool) for _ in LY]; segs = []; done = []; fl = collections.Counter()
                for p in pl:
                    ks = [k for k in range(NL) if p.IsOnLayer(LY[k]["lid"])]
                    if not ks:
                        continue
                    pc = cell(tomm(p.GetPosition().x), tomm(p.GetPosition().y))
                    if not (0 <= pc[0] < H and 0 <= pc[1] < W):
                        fl["outside"] += 1; continue
                    if not done:
                        seeded = False
                        for k in ks:
                            if np.isfinite(costs[k][pc]):
                                trees[k] = [pc]; masks[k][pc] = True; seeded = True
                        if seeded:
                            done.append(p)
                        else:
                            fl["pin_blocked"] += 1
                        continue
                    best_ = None
                    for k in ks:
                        if not trees[k]:
                            continue
                        ta = np.array(trees[k])
                        near = ta[np.argmin(np.maximum(abs(ta[:, 0] - pc[0]), abs(ta[:, 1] - pc[1])))]
                        Mg = CROP
                        ci0, ci1 = max(min(near[0], pc[0]) - Mg, 0), min(max(near[0], pc[0]) + Mg + 1, H)
                        cj0, cj1 = max(min(near[1], pc[1]) - Mg, 0), min(max(near[1], pc[1]) + Mg + 1, W)
                        sub = costs[k][ci0:ci1, cj0:cj1]
                        srcs = [(a - ci0, b - cj0) for a, b in trees[k] if ci0 <= a < ci1 and cj0 <= b < cj1]
                        path, st = astar(sub, srcs, (pc[0] - ci0, pc[1] - cj0), G)
                        if path is None:
                            fl[st.split(":")[0]] += 1; continue
                        path = [(a + ci0, b + cj0) for a, b in path]
                        pcost = float(sum(costs[k][c] for c in path))
                        if best_ is None or pcost < best_[0]:
                            best_ = (pcost, k, path)
                    if best_ is None:
                        continue
                    _, k, path = best_
                    for c in path:
                        masks[k][c] = True
                    trees[k] = list(set(trees[k]) | set(path))
                    for k2 in ks:   # a through-hole pin also joins the other layer's copper (seed)
                        if k2 != k and np.isfinite(costs[k2][pc]) and pc not in trees[k2]:
                            trees[k2].append(pc); masks[k2][pc] = True
                    segs.append((k, path)); done.append(p)
                pinlay = {id(p): [k for k in range(NL) if masks[k][cell(tomm(p.GetPosition().x), tomm(p.GetPosition().y))]] for p in done
                          if 0 <= cell(tomm(p.GetPosition().x), tomm(p.GetPosition().y))[0] < H and 0 <= cell(tomm(p.GetPosition().x), tomm(p.GetPosition().y))[1] < W}
                return done, segs, masks, fl, pinlay

            def score_of(reached):
                s = 0
                for g in gis:
                    for p, q in recs[g][2]:
                        dn = {id(x) for x in reached.get(p.GetNetCode(), [])}
                        if id(p) in dn and id(q) in dn and len(dn) > 1:
                            s += 1
                return s

            def conflicts(n_, got_, totals):
                return [got_[n_][2][k] & ((totals[k] - infl[n_][k]) > 0) for k in range(NL)]

            best = None; stale = 0; npass = 0; hist_log = []
            for ps in range(NPASS):
                npass = ps + 1
                pf = min(PF0 * PFG ** ps, 200.0)
                got = {}
                for n_ in nets_ord:
                    for k in range(NL):
                        cnt[k] -= infl[n_][k].astype(np.int16)
                    done, segs, masks, fl, pinlay = lay_net(n_, pf)
                    infl[n_] = [binary_dilation(masks[k], structure=dsk) if masks[k].any() else np.zeros((H, W), bool) for k in range(NL)]
                    for k in range(NL):
                        cnt[k] += infl[n_][k].astype(np.int16)
                    got[n_] = (done, segs, masks, fl, pinlay)
                confl = {n_: conflicts(n_, got, cnt) for n_ in nets_ord}
                nconf = int(sum(c.sum() for cl in confl.values() for c in cl))
                if os.environ.get('DUMP') and NL == 1:
                    pairs = collections.Counter(); zone = collections.Counter(); cells = []
                    pxy = {n_: np.array([[tomm(q.GetPosition().x), tomm(q.GetPosition().y)] for q in nets[n_].values()]) for n_ in nets_ord}
                    allxy = np.array([[tomm(q.GetPosition().x), tomm(q.GetPosition().y)] for q in allp])
                    for n_, cl in confl.items():
                        for (i_, j_) in np.argwhere(cl[0]):
                            oth = [m_ for m_ in nets_ord if m_ != n_ and infl[m_][0][i_, j_]]
                            for m_ in oth:
                                if n_ < m_: pairs[(n_, m_)] += 1
                            x_, y_ = ctr(i_, j_)
                            dmin = min(np.hypot(*(pxy[k_] - [x_, y_]).T).min() for k_ in [n_] + oth)
                            ndist = np.hypot(*(allxy - [x_, y_]).T)
                            z_ = 'pin_escape' if dmin <= 1.0 else ('pad_gap' if (ndist <= 1.9).sum() >= 2 else 'open_field')
                            zone[z_] += 1; cells.append((x_, y_, z_))
                    LASTDUMP[(ck, lname)] = dict(pass_=ps, shared=nconf, zone=dict(zone), pairs=[(int(a_), int(b_), v) for (a_, b_), v in pairs.most_common(10)], cells=cells)
                for cl in confl.values():
                    for k in range(NL):
                        if cl[k].any():
                            hist[k][binary_dilation(cl[k], structure=np.ones((3, 3), bool))] += 1.0
                # legal repair: drop the net with most conflict cells until none (dropped wires stay open)
                live = [n_ for n_ in nets_ord if any(m.any() for m in got[n_][2])]
                while True:
                    tot_l = [np.zeros((H, W), np.int16) for _ in LY]
                    for n_ in live:
                        for k in range(NL):
                            tot_l[k] += infl[n_][k].astype(np.int16)
                    cn = {n_: int(sum(c.sum() for c in conflicts(n_, got, tot_l))) for n_ in live}
                    worst = max(cn, key=cn.get) if cn else None
                    if worst is None or cn[worst] == 0:
                        break
                    live.remove(worst)
                reached = {n_: got[n_][0] for n_ in live}
                sc = score_of(reached)
                hist_log.append((ps, nconf, len(live), sc))
                fl_all = collections.Counter()
                for n_ in nets_ord:
                    fl_all.update(got[n_][3])
                print("  pass %d pf=%.1f shared_cells=%d nets kept %d/%d wires %d fails %s t=%.0fs" % (ps, pf, nconf, len(live), len(nets_ord), sc, dict(fl_all), time.time() - T0), file=sys.stderr, flush=True)
                if best is None or sc > best[0]:
                    best = (sc, ps, nconf, {n_: got[n_] for n_ in live}, reached); stale = 0
                else:
                    stale += 1
                if nconf == 0 or stale >= 3:
                    break
            fails = collections.Counter()
            for n_, g_ in best[3].items():
                fails.update(g_[3])
            reached_pins = best[4]
            tracks = [(n_, [(LY[k]["lid"], path) for k, path in g_[1]], {pid: [LY[k]["lid"] for k in ks_] for pid, ks_ in g_[4].items()})
                      for n_, g_ in best[3].items() if len(g_[0]) > 1 or g_[1]]
            nets_full = sum(1 for n_, g_ in best[3].items() if len(g_[0]) == len(nets[n_]))
            passes_info = dict(passes=npass, best_pass=best[1], log=hist_log)
            # wires: pair (p,q) laid when both reached
            wl = collections.Counter(); wt = collections.Counter()
            for g in gis:
                for p, q in recs[g][2]:
                    wt[recs[g][1]["why"]] += 1
                    dn = {id(x) for x in reached_pins.get(p.GetNetCode(), [])}
                    if id(p) in dn and id(q) in dn and len(dn) > 1:
                        wl[recs[g][1]["why"]] += 1
            res[lname] = dict(wires_laid=dict(wl), wires=dict(wt), nets_full=nets_full, nets=len(nets), fails=dict(fails),
                              tracks=tracks, reached=reached_pins, **passes_info)
            print("chain %s %s laid %s of %s full %d/%d fails %s t=%.0fs" % (ck, lname, dict(wl), dict(wt), nets_full, len(nets), dict(fails), time.time() - T0), file=sys.stderr, flush=True)
        best = max(res, key=lambda k_: sum(res[k_]["wires_laid"].values()))
        r = res[best]
        # emit tracks of the best layer group
        for n_, segs, pinl in r["tracks"]:
            for lid_, path in segs:
                pts = [ctr(*c) for c in path]
                for a_, b_ in zip(pts, pts[1:]):
                    PLACED[lid_] += [a_, ((a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2)]
                PLACED[lid_].append(pts[-1])
                # collapse collinear
                keep = [pts[0]]
                dirs = [(path[k + 1][0] - path[k][0], path[k + 1][1] - path[k][1]) for k in range(len(path) - 1)]
                for k in range(1, len(dirs)):
                    if dirs[k] != dirs[k - 1]:
                        keep.append(pts[k])
                keep.append(pts[-1])
                for a_, b_ in zip(keep, keep[1:]):
                    t = pcbnew.PCB_TRACK(board)
                    t.SetStart(pcbnew.VECTOR2I(mm(a_[0]), mm(a_[1]))); t.SetEnd(pcbnew.VECTOR2I(mm(b_[0]), mm(b_[1])))
                    t.SetWidth(mm(w)); t.SetLayer(lid_); t.SetNetCode(n_); board.Add(t)
            # stubs pad-centre -> its cell centre, on each layer the pin's cell is copper on
            for p in r["reached"][n_]:
                c = cell(tomm(p.GetPosition().x), tomm(p.GetPosition().y))
                a_ = (tomm(p.GetPosition().x), tomm(p.GetPosition().y)); b_ = ctr(*c)
                if math.hypot(a_[0] - b_[0], a_[1] - b_[1]) > 1e-4:
                    for lid_ in pinl.get(id(p), []):
                        t = pcbnew.PCB_TRACK(board)
                        t.SetStart(pcbnew.VECTOR2I(mm(a_[0]), mm(a_[1]))); t.SetEnd(pcbnew.VECTOR2I(mm(b_[0]), mm(b_[1])))
                        t.SetWidth(mm(w)); t.SetLayer(lid_); t.SetNetCode(n_); board.Add(t)
        for k_ in res:
            for kk in ("tracks", "reached", "lid"):
                res[k_].pop(kk, None)
