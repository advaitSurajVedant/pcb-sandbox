p = "router/core/spine.py"
s = open(p).read()
# symmetric window
a = s.index("def end_window(")
b = s.index("def window_extra(")
s = s[:a] + '''def end_window(es, c, out, nrm):
    """window (x0, y0, nx, ny) at FRES: a square round the pin row that holds every slot line (any side) and the room between"""
    A = np.array([np.array(e, float) for e in es] + [np.array(c, float)])
    R = max(LE_LIST) + max(SHIFTS) + 3.0
    lo, hi = A.min(0) - R, A.max(0) + R
    return float(lo[0]), float(lo[1]), int((hi[0] - lo[0]) / FRES) + 1, int((hi[1] - lo[1]) / FRES) + 1


''' + s[b:]
s = s.replace("        cand_a, cand_b = _leave(ea, ca, D, x0, y0, RES), _leave(eb, cb, D, x0, y0, RES)",
              "        cand_a, cand_b = _leave(ea, ca, D, x0, y0, RES), _leave(eb, cb, D, x0, y0, RES)\n        if MODE == 'E':\n            cand_a = cand_b = [(0, -1), (0, 1), (-1, 0), (1, 0)]")
# per-end cache of legs result
s = s.replace("                        for nm_, es_, c_, t_, o_, ord_, lays_ in ((\"A\", ea, ca, tA, pa_dir, oa_, sl), (\"B\", eb, cb, tB, pb_dir, ob2_, gl)):\n                            got = None\n",
              "                        for nm_, es_, c_, t_, o_, ord_, lays_ in ((\"A\", ea, ca, tA, pa_dir, oa_, sl), (\"B\", eb, cb, tB, pb_dir, ob2_, gl)):\n                            got = None\n                            ck_ = (nm_, tuple(o_), tuple(ord_))\n                            if ck_ in legres:\n                                res_[nm_] = legres[ck_]\n                                continue\n")
s = s.replace("                            res_[nm_] = got\n", "                            res_[nm_] = legres[ck_] = got\n")
s = s.replace("        legcache = {}", "        legcache = {}\n        legres = {}")
open(p, "w").write(s)
