p = "router/core/spine.py"
s = open(p).read()
# esc_legs: shift param + prefilter
s = s.replace("order, Le, li, x0, y0, nx, ny, cache):", "order, Le, li, shift, D, x0, y0, nx, ny, cache):")
s = s.replace("slots[i] = tuple(np.array(c) + np.array(out, float) * Le + nrm * (k - (n - 1) / 2) * PITCH)",
              "slots[i] = tuple(np.array(c) + np.array(out, float) * Le + nrm * (shift + (k - (n - 1) / 2) * PITCH))\n"
              "        ii, jj = int(round((slots[i][0] - x0) / RES)), int(round((slots[i][1] - y0) / RES))\n"
              "        if not (0 <= ii < nx and 0 <= jj < ny) or D[li][ii, jj] < W / 2 + CLR + MARG:\n"
              "            return None, 'slot %d blocked' % i")
a = s.index("                    legsA = legsB = None")
b = s.index("                    q, w_ = spine_search(D, x0, y0, nx, ny, hw, rowhw, sa, sb")
new = '''                    legsA = legsB = None
                    if MODE == "E":
                        nets_ = [w["nets"][0] for w in ws]
                        tA, tB = np.array(pa_dir, float), -np.array(pb_dir, float)
                        res_ = {}
                        for nm_, es_, c_, t_, o_, ord_, lays_ in (("A", ea, ca, tA, pa_dir, oa_, sl), ("B", eb, cb, tB, pb_dir, ob2_, gl)):
                            got = None
                            for Le in LE_LIST:
                                for sh in SHIFTS:
                                    for li_ in lays_:
                                        lg_, sl_ = esc_legs(b, own, extra, es_, nets_, c_, t_, o_, ord_, Le, li_, sh, D, x0, y0, nx, ny, legcache)
                                        if lg_ is not None:
                                            got = (lg_, Le, sh, li_)
                                            break
                                    if got:
                                        break
                                if got:
                                    break
                            res_[nm_] = got
                        if res_["A"] is None or res_["B"] is None:
                            why = "legs blocked (%s)" % ",".join(k for k, v in res_.items() if v is None)
                            continue
                        legsA, legsB = res_["A"][0], res_["B"][0]
                        ta = (res_["A"][1] + 1.2, [res_["A"][3]], res_["A"][2])
                        tb = (res_["B"][1] + 1.2, [res_["B"][3]], res_["B"][2])
                        esc_used = 0.0
                        nA, nB = np.array([-pa_dir[1], pa_dir[0]]), np.array([pb_dir[1], -pb_dir[0]])
                        sa = (ca[0] + pa_dir[0] * ta[0] + nA[0] * ta[2], ca[1] + pa_dir[1] * ta[0] + nA[1] * ta[2])
                        sb = (cb[0] + pb_dir[0] * tb[0] + nB[0] * tb[2], cb[1] + pb_dir[1] * tb[0] + nB[1] * tb[2])
                    else:
                        ESC = 1.6
                        La = ESC + max(spread - hw + W / 2, 0.0) + 0.3
                        ta, tb, esc_used = (La, sl), (La, gl), ESC
                        sa = (ca[0] + pa_dir[0] * ta[0], ca[1] + pa_dir[1] * ta[0])
                        sb = (cb[0] + pb_dir[0] * tb[0], cb[1] + pb_dir[1] * tb[0])
'''
s = s[:a] + new + s[b:]
s = s.replace("LE_LIST = (2.5, 3.5, 4.5, 6.0, 8.0)", "LE_LIST = (2.0, 3.0, 4.0, 5.0, 6.5, 8.0)\nSHIFTS = (0.0, 1.0, -1.0, 2.0, -2.0, 3.5, -3.5, 5.0, -5.0, 7.0, -7.0)")
open(p, "w").write(s)
