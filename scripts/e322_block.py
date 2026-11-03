            # E322: negotiated congestion (PathFinder). Every pass re-lays every net of the chain; a cell inside another net's
            # inflated copper costs pf*count more (pf grows each pass) plus a history cost for cells that stayed shared.
            ordn = sorted(nets, key=lambda n_: float(np.mean([(tomm(p.GetPosition().x) - c0[0]) * nrm[0] + (tomm(p.GetPosition().y) - c0[1]) * nrm[1] for p in nets[n_].values()])))
            nets_ord = ordn[:NMAX]
            blk = {}
            for n_ in nets_ord:
                own = np.zeros((H, W), np.int16)
                for (i0, j0, i1, j1) in padcov.get(n_, []):
                    own[i0:i1 + 1, j0:j1 + 1] += 1
                blk[n_] = ((cover - own) > 0) | edge | rule | laid
            infl = {n_: np.zeros((H, W), bool) for n_ in nets_ord}
            cnt = np.zeros((H, W), np.int16)
            hist = np.zeros((H, W), np.float32)
            dsk = disk(mtrk)

            def lay_net(n_, pf):
                pl = list(nets[n_].values())
                cost = (1.0 + pf * (cnt - infl[n_]) + hist).astype(np.float32)
                cost[blk[n_]] = np.inf
                on_layer = [p for p in pl if p.IsOnLayer(lid)]
                on_layer.sort(key=lambda p: (tomm(p.GetPosition().x) - c0[0]) * ax[0] + (tomm(p.GetPosition().y) - c0[1]) * ax[1])
                tree = []; mask = np.zeros((H, W), bool); segs = []; done = []; fl = collections.Counter()
                for p in on_layer:
                    pc = cell(tomm(p.GetPosition().x), tomm(p.GetPosition().y))
                    if not (0 <= pc[0] < H and 0 <= pc[1] < W):
                        fl["outside"] += 1; continue
                    if not tree:
                        if np.isfinite(cost[pc]):
                            tree = [pc]; mask[pc] = True; done.append(p)
                        else:
                            fl["pin_blocked"] += 1
                        continue
                    path, st = astar(cost, tree, pc, G)
                    if path is None:
                        fl[st.split(":")[0]] += 1; continue
                    for c in path:
                        mask[c] = True
                    tree = list(set(tree) | set(path))
                    segs.append(path); done.append(p)
                return done, segs, mask, fl

            def score_of(reached):
                s = 0
                for g in gis:
                    for p, q in recs[g][2]:
                        dn = {id(x) for x in reached.get(p.GetNetCode(), [])}
                        if id(p) in dn and id(q) in dn and len(dn) > 1:
                            s += 1
                return s

            best = None; stale = 0; npass = 0; hist_log = []
            for ps in range(NPASS):
                npass = ps + 1
                pf = min(0.6 * 1.5 ** ps, 60.0)
                got = {}
                for n_ in nets_ord:
                    cnt -= infl[n_].astype(np.int16)
                    done, segs, mask, fl = lay_net(n_, pf)
                    infl[n_] = binary_dilation(mask, structure=dsk) if mask.any() else np.zeros((H, W), bool)
                    cnt += infl[n_].astype(np.int16)
                    got[n_] = (done, segs, mask, fl)
                confl = {n_: got[n_][2] & ((cnt - infl[n_]) > 0) for n_ in nets_ord}
                nconf = int(sum(c.sum() for c in confl.values()))
                for c in confl.values():
                    if c.any():
                        hist[binary_dilation(c, structure=np.ones((3, 3), bool))] += 1.0
                # legal repair: drop the net with most conflict cells until none (dropped wires stay open)
                live = [n_ for n_ in nets_ord if got[n_][2].any()]
                while True:
                    tot_l = np.zeros((H, W), np.int16)
                    for n_ in live:
                        tot_l += infl[n_].astype(np.int16)
                    cn = {n_: int((got[n_][2] & ((tot_l - infl[n_]) > 0)).sum()) for n_ in live}
                    worst = max(cn, key=cn.get) if cn else None
                    if worst is None or cn[worst] == 0:
                        break
                    live.remove(worst)
                reached = {n_: got[n_][0] for n_ in live}
                sc = score_of(reached)
                hist_log.append((ps, nconf, len(live), sc))
                print("  pass %d pf=%.1f shared_cells=%d nets kept %d/%d wires %d t=%.0fs" % (ps, pf, nconf, len(live), len(nets_ord), sc, time.time() - T0), file=sys.stderr, flush=True)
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
            tracks = [(n_, g_[1], []) for n_, g_ in best[3].items() if len(g_[0]) > 1 or g_[1]]
            nets_full = sum(1 for n_, g_ in best[3].items() if len(g_[0]) == len(nets[n_]))
            passes_info = dict(passes=npass, best_pass=best[1], log=hist_log)
