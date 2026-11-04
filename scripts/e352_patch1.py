p = 'router/fr_keepout/e340_replay_lay.py'
s = open(p).read()
a = "ob = (C.edge | C.laid_masks[L] | Mg[L])[i0:i1, j0:j1].copy()"
b = "ob = (C.edge | C.laid_masks[L])[i0:i1, j0:j1] | mg_view(L, 'all', (i0, i1, j0, j1))"
assert s.count(a) == 1
s = s.replace(a, b)
a = "ob = (C.pad_mask(L, skip, clr) | C.edge | C.laid_masks[L] | Mg[L])[i0:i1, j0:j1].copy()"
b = "ob = (C.pad_mask(L, skip, clr) | C.edge | C.laid_masks[L])[i0:i1, j0:j1] | mg_view(L, 'all', (i0, i1, j0, j1))"
assert s.count(a) == 1
s = s.replace(a, b)
i = s.index("                def _try(use_mg")
j = s.index("                _rt = dict(noMg=")
new = '''                def _try(use_mg, use_laid, rr, WW=Ww, mgmode="all"):
                    r2 = int(rr / G)
                    a0, a1 = max(min(ia[0], ib[0]) - r2, 0), min(max(ia[0], ib[0]) + r2 + 1, H)
                    b0, b1 = max(min(ia[1], ib[1]) - r2, 0), min(max(ia[1], ib[1]) + r2 + 1, W)
                    win = (a0, a1, b0, b1)
                    m_ = C.edge if C.E350 else (C.pad_mask(L, skip, clr) | C.edge)   # E352: same exact pad test as the search
                    if use_laid:
                        m_ = m_ | C.laid_masks[L]
                    o2 = m_[a0:a1, b0:b1].copy()
                    if use_mg:
                        o2 = o2 | mg_view(L, mgmode, win)
                    for (ci, cj) in (ia, ib):
                        o2[max(ci - a0 - 3, 0):max(ci - a0 + 4, 0), max(cj - b0 - 3, 0):max(cj - b0 + 4, 0)] = False
                    if C.E350:
                        pf2 = C.pad_free(L, skip, 0.0, w / 2 + clr - 0.03 + float(_os.environ.get("E350_MARG", "0")), win)[0]
                        for (ci, cj) in (ia, ib):
                            pf2[max(ci - a0 - 1, 0):max(ci - a0 + 2, 0), max(cj - b0 - 1, 0):max(cj - b0 + 2, 0)] = True
                        f2 = [pf2 & ~binary_dilation(o2, structure=C.line_elem(d, WW)) for d in range(8)]
                    else:
                        f2 = [~binary_dilation(o2, structure=C.line_elem(d, WW)) for d in range(8)]
                    l2 = label(np.any(f2, axis=0), structure=np.ones((3, 3), int))[0]
                    return bool(C.search(o2, WW, (ia[0] - a0, ia[1] - b0), (ib[0] - a0, ib[1] - b0), 0.5, f2, l2, None))
'''
s = s[:i] + new + s[j:]
a = "_rt = dict(noMg=_try(False, True, 12.0),"
assert s.count(a) == 1
s = s.replace(a, a + " noMgSame=_try(True, True, 12.0, mgmode='nosame'), noMgOther=_try(True, True, 12.0, mgmode='noother'),")
open(p, 'w').write(s)
print("ok")
