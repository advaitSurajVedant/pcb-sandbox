import re
p='router/core/spine.py'
s=open(p).read()
a="""        D0, bans, rep_att = D, list(bans_init), []
        legcache = {}
"""
b="""        D0, bans, rep_att = D, list(bans_init), []
        if E248 and MODE in ('E', 'DE') and n > 1 and not bans_init:
            # E248 step 2: a bus is one planar ribbon only if pins keep their order at both ends (same frame of travel).
            best_ = (-1, None)
            for pa_ in cand_a:
                for pb_ in cand_b:
                    oa0 = sorted(range(n), key=lambda i: (pa_[0] * (ea[i][1] - ca[1]) - pa_[1] * (ea[i][0] - ca[0])))
                    ob0 = sorted(range(n), key=lambda i: (-(-pb_[0]) * 0 + (-pb_[0]) * (eb[i][1] - cb[1]) - (-pb_[1]) * (eb[i][0] - cb[0])))
                    posb = {w_: r_ for r_, w_ in enumerate(ob0)}
                    seq = [posb[i] for i in oa0]
                    tails, idxl, prev = [], [], [-1] * n
                    import bisect
                    for q_, v_ in enumerate(seq):
                        r_ = bisect.bisect_left([seq[t_] for t_ in tails], v_)
                        if r_ == len(tails):
                            tails.append(q_)
                        else:
                            tails[r_] = q_
                        prev[q_] = tails[r_ - 1] if r_ > 0 else -1
                    keep, q_ = [], tails[-1]
                    while q_ >= 0:
                        keep.append(oa0[q_])
                        q_ = prev[q_]
                    if len(keep) > best_[0]:
                        best_ = (len(keep), sorted(keep))
            E248_STATS.setdefault("buses", 0)
            E248_STATS["buses"] += 1
            if best_[0] < n:
                E248_STATS["split" if best_[0] >= 2 else "dropped_order"] = E248_STATS.get("split" if best_[0] >= 2 else "dropped_order", 0) + 1
                E248_STATS["wires_left_to_search"] = E248_STATS.get("wires_left_to_search", 0) + n - max(best_[0], 0)
                sub = [idxs[i] for i in best_[1]] if best_[0] >= 2 else []
                for k in idxs:
                    if k not in sub:
                        bd[k]["dpts"], bd[k]["plan"] = None, None
                if sub:
                    plan_group(gk, sub, [(0, 0, 0, 0)][:0] or ())
                else:
                    report.append(dict(bus=str(gk), n=n, nets=[w["nets"][0] for w in ws], why="pin order differs at the two ends"))
                return
        legcache = {}
"""
assert a in s
s=s.replace(a,b)
a="""                    oa_ = sorted(range(n), key=lambda i: cr_(np.array(pa_dir), ea[i], ca))
                    ob2_ = sorted(range(n), key=lambda i: cr_(-np.array(pb_dir), eb[i], cb))
"""
b=a+"""                    if E248 and oa_ != ob2_:
                        continue
"""
assert a in s
s=s.replace(a,b)
a="""        if pts is None:
            return
        for lane_k, i in enumerate(oa):"""
b="""        if pts is None:
            return
        if E248 and any(k_[3] in ('self', 'wire') for k_ in bad):
            E248_STATS["dropped_check"] = E248_STATS.get("dropped_check", 0) + 1
            for k in idxs:
                bd[k]["dpts"], bd[k]["plan"] = None, None
            rep["why"] = "plan check not clean: " + str(sorted({k_[3] for k_ in bad}))
            report.append(rep)
            return
        for lane_k, i in enumerate(oa):"""
assert a in s
s=s.replace(a,b)
s=s.replace("LEGAL_LOG = []","LEGAL_LOG = []\nE248_STATS = {}",1)
s=s.replace('    (Path(out) / "plan.json").write_text','    print("E248_STATS", E248_STATS, flush=True)\n    (Path(out) / "plan.json").write_text',1)
open(p,'w').write(s)
