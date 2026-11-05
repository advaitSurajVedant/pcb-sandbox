import re
p = "router/fr_keepout/e340_replay_lay.py"
s = open(p).read()
s = s.replace("""    def search_leg(a, b, L, skip, gpts=None):
        ia, ib = C.ridx(*a), C.ridx(*b)
        r = int(12.0 / G)
        i0, i1 = max(min(ia[0], ib[0]) - r, 0), min(max(ia[0], ib[0]) + r + 1, H)
        j0, j1 = max(min(ia[1], ib[1]) - r, 0), min(max(ia[1], ib[1]) + r + 1, W)
""", """    def search_leg(a, b, L, skip, gpts=None):
        if not RES:
            return _search_leg(a, b, L, skip, gpts, "")
        r_ = _search_leg(a, b, L, skip, gpts, "block")
        if r_ is None and E360S["last_rm"]:
            E360S["blocks"] += 1; E360S["retries"] += 1
            r_ = _search_leg(a, b, L, skip, gpts, "cost")
            if r_ is not None:
                E360S["retry_ok"] += 1
        if r_ is not None:
            E360S["legs"] += 1
        return r_

    def _search_leg(a, b, L, skip, gpts=None, mode=""):
        ia, ib = C.ridx(*a), C.ridx(*b)
        r = int(12.0 / G)
        i0, i1 = max(min(ia[0], ib[0]) - r, 0), min(max(ia[0], ib[0]) + r + 1, H)
        j0, j1 = max(min(ia[1], ib[1]) - r, 0), min(max(ia[1], ib[1]) + r + 1, W)
        RM = None
        if mode:
            RM = _e360.reserved_window([LANES[j][L] for j in range(len(uw)) if j not in DONE_K and j != LEGK[0] and L in LANES[j]],
                                       (i0, i1, j0, j1), hq + 1)
            E360S["last_rm"] = bool(RM.any())
            if mode == "block" and not E360S["last_rm"]:
                RM = None
""", 1)
s = s.replace("""            ob = (C.edge | C.laid_masks[L])[i0:i1, j0:j1] | mg_view(L, 'all', (i0, i1, j0, j1))
            for (ci, cj) in (ia, ib):
                ob[max(ci - i0 - 3""", """            ob = (C.edge | C.laid_masks[L])[i0:i1, j0:j1] | mg_view(L, 'all', (i0, i1, j0, j1))
            if RM is not None and mode == "block":
                ob = ob | RM
            for (ci, cj) in (ia, ib):
                ob[max(ci - i0 - 3""", 1)
s = s.replace("""            ob = (C.pad_mask(L, skip, clr) | C.edge | C.laid_masks[L])[i0:i1, j0:j1] | mg_view(L, 'all', (i0, i1, j0, j1))
""", """            ob = (C.pad_mask(L, skip, clr) | C.edge | C.laid_masks[L])[i0:i1, j0:j1] | mg_view(L, 'all', (i0, i1, j0, j1))
            if RM is not None and mode == "block":
                ob = ob | RM
""", 1)
s = s.replace("0.5, fr, lab, gm)\n        if _os.environ.get(\"E348_LOG\"):", "0.5, fr, lab, gm, RM if mode == \"cost\" else None)\n        if _os.environ.get(\"E348_LOG\"):", 1)
open(p, "w").write(s)
