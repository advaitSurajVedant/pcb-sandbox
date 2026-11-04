import re
f='router/fr_keepout/e340_replay_lay.py'
s=open(f).read()
old_start=s.index("        if k in RIB:   # E352")
old_end=s.index("        if not rib_done and len(pieces) > 2")
new='''        if k in RIB:   # E352 step 2: this wire as an offset of the bundle's leader; pin-row fan built geometrically, search only if the fan fails
            import time as _tm
            off, Lr = RIB[k]
            skip_r = {p.GetNetCode()}
            acc_r = lambda: {Lr: list(C.accepted.get(Lr, [])) + gp[Lr]}
            def _ok(pp):
                C.CUR_OWN[:] = []
                return len(pp) < 2 or (C.valid([pp], Lr, skip_r, w, clr, acc_r()) and edge_ok(pp))
            def _fan(A, B):
                if math.hypot(A[0] - B[0], A[1] - B[1]) <= 2 * G:
                    return [A, B]
                dx, dy = B[0] - A[0], B[1] - A[1]
                m_ = min(abs(dx), abs(dy))
                cs = [[A, B], [A, (B[0], A[1]), B], [A, (A[0], B[1]), B],
                      [A, (A[0] + math.copysign(m_, dx), A[1] + math.copysign(m_, dy)), B]]
                for c_ in cs:
                    if _ok(c_):
                        return c_
                return None
            t0 = _tm.time()
            j1 = _fan(P, off[0]); j2 = _fan(off[-1], Q)
            RS["t_fan"] = RS.get("t_fan", 0) + _tm.time() - t0
            t0 = _tm.time()
            if j1 is None and RIB_BAD[0] < 3:
                j1 = search_leg(P, off[0], Lr, skip_r)
            if j2 is None and RIB_BAD[0] < 3:
                j2 = search_leg(off[-1], Q, Lr, skip_r)
            RS["t_join"] = RS.get("t_join", 0) + _tm.time() - t0
            if j1 is None or j2 is None:
                RS["join_fail"] += 1
                RS["jf_head" if j1 is None else "jf_tail"] = RS.get("jf_head" if j1 is None else "jf_tail", 0) + 1
            else:
                rpts = j1 + off[1:] + j2[1:]
                t0 = _tm.time()
                good_r = _ok(rpts)
                RS["t_check"] = RS.get("t_check", 0) + _tm.time() - t0
                if good_r:
                    pieces, vs, rib_done = [(rpts, Lr)], [], True
                    RS["offset"] += 1
                    RIB_BAD[1] += 1
                else:
                    RS["check_fail"] += 1
                    n1 = len(j1)
                    if not edge_ok(rpts):
                        pl = "edge"
                    else:
                        pl = "head" if not _ok(j1) else ("tail" if not _ok(j2) else "middle")
                        C.CUR_OWN[:] = []
                        pad_only = C.valid([off], Lr, skip_r, w, clr, {Lr: []})
                        pl += "_copper" if pad_only else "_pad"
                    RS["cf_" + pl] = RS.get("cf_" + pl, 0) + 1
            if not rib_done:
                RS["fallback"] += 1
                RIB_BAD[0] += 1
                if RIB_BAD[0] >= 3 and RIB_BAD[1] == 0:
                    RIB.clear()   # cap: a ribbon that fails 3 times with no success stops costing time
'''
s=s[:old_start]+new+s[old_end:]
s=s.replace("    RIB = {}   # E352: wire index","    RIB_BAD = [0, 0]\n    RIB = {}   # E352: wire index",1)
open(f,'w').write(s)
