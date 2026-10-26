p='router/bundle_finish/lay.py'
s=open(p).read()
i=s.index('def _dump'); j=s.index('def lay(board')
new='''def _dump(board, net, nc, w, pts, made):
    """E110: every track (laid or moved by the shift) closer to another net's via than pad radius + half width +
    clearance (diagnostic only). where: pad-end = the track touches a pad of its net at an end, else mid."""
    dsm = board.GetDesignSettings().m_MinClearance
    new = {id(t) for t in made}
    vias = [(t, t.GetPosition().x / MM, t.GetPosition().y / MM, t.GetWidth(pcbnew.F_Cu) / MM / 2)
            for t in board.GetTracks() if t.Type() == pcbnew.PCB_VIA_T]
    out = []
    for t in board.GetTracks():
        if t.Type() != pcbnew.PCB_TRACK_T:
            continue
        tn = t.GetNetname()
        tc = board.GetDesignSettings().m_NetSettings.GetEffectiveNetClass(tn)
        clr = max((tc.GetClearance() if tc else 0) or 0, dsm) / MM
        a = (t.GetStart().x / MM, t.GetStart().y / MM)
        b = (t.GetEnd().x / MM, t.GetEnd().y / MM)
        hw = t.GetWidth() / MM / 2
        ends = []
        for e in (t.GetStart(), t.GetEnd()):
            ends.append(any(p.GetNetname() == tn and p.HitTest(e) for p in board.GetPads()))
        for v, vx, vy, r in vias:
            if v.GetNetname() == tn:
                continue
            gap = _seg_dist((vx, vy), a, b) - r - hw
            if gap < clr - 1e-4:
                out.append(dict(track_net=tn, laid_by_move=id(t) in new, this_net=net, layer=int(t.GetLayer()),
                                seg=[list(a), list(b)], seglen=math.dist(a, b), pad_end=ends,
                                where="pad-end" if any(ends) else "mid", via_net=v.GetNetname(), via_xy=[vx, vy],
                                via_r=r, req=clr, gap=gap, short=clr - gap, via_laid_by_move=id(v) in new))
    LAST_DUMP[:] = out


'''
open(p,'w').write(s[:i]+new+s[j:])
