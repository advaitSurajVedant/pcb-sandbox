p = "router/fr_keepout/lane_ribbon_lay.py"
s = open(p).read()
def rep(a, b, cnt=1):
    global s
    assert s.count(a) == cnt, (a, s.count(a))
    s = s.replace(a, b)
rep('MIN_RUN = 2.0\n', 'MIN_RUN = 2.0\nEXACT = __import__("os").environ.get("E338_EXACT", "") == "1"   # E338: grid only proposes cells; the exact check decides (no doubled clearance)\n')
rep('    h = int(width / 2 / G) + 1\n    e = np.zeros', '    if EXACT:\n        width = width - G\n    h = int(width / 2 / G) + 1\n    e = np.zeros')
rep('        m = np.zeros((H, W), bool)\n        for p in allpads:\n            if not p.IsOnLayer(layer)', '        m = np.zeros((H, W), bool)\n        if EXACT:\n            clr = 0.0\n        for p in allpads:\n            if not p.IsOnLayer(layer)')
rep('edge[:6, :] = edge[-6:, :] = True; edge[:, :6] = edge[:, -6:] = True', '_em = 2 if EXACT else 6\n    edge[:_em, :] = edge[-_em:, :] = True; edge[:, :_em] = edge[:, -_em:] = True')
rep('paint(laid_masks[lay], i, j, d, Wr + 2 * clr)', 'paint(laid_masks[lay], i, j, d, PW)', 2)
rep('paint(laid_masks[other], i, j, d, Wr + 2 * clr)', 'paint(laid_masks[other], i, j, d, PW)', 1)
rep('        Wr = (n - 1) * pe + w + 2 * clr\n', '        Wr = (n - 1) * pe + w + 2 * clr\n        PW = Wr - 2 * clr if EXACT else Wr + 2 * clr\n')
rep('hq = int(math.ceil((w / 2 + clr) / G))', 'hq = int(math.ceil((w / 2 + (0 if EXACT else clr)) / G))')
rep('    if ORA:\n        db_ = pcbnew.LoadBoard', '    if ORA or _E.get("E338_REPLAY", ""):\n        db_ = pcbnew.LoadBoard')
rep('        PW = Wr - 2 * clr if EXACT else Wr + 2 * clr\n', '''        PW = Wr - 2 * clr if EXACT else Wr + 2 * clr
        if _E.get("E338_REPLAY", ""):   # E338 part A: replay the designer's copper of this group's nets through the lay's blocking map
            from router.fr_keepout import e338_replay as _rp
            rec.update(replay=_rp.replay(dict(uw=uw, DT=DT, pad_mask=pad_mask, edge=edge, line_elem=line_elem, ridx=ridx, H=H, W=W, w=w,
                                              clr=clr, G=G, allpads=allpads, tomm=tomm, F_Cu=pcbnew.F_Cu, B_Cu=pcbnew.B_Cu, X0=X0, Y0=Y0)))
            groups_out.append(rec); continue
''')
open(p, "w").write(s)
