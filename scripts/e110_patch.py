import re
p='router/bundle_finish/lay.py'
s=open(p).read()
s=s.replace('''def lay(board, net''','''LAST_DUMP = []


def _dump(board, net, nc, w, pts, made):
    """E110: every laid segment closer to another net's via than pad radius + half width + clearance (diagnostic only)."""
    clr = max((nc.GetClearance() if nc else 0) or 0, board.GetDesignSettings().m_MinClearance) / MM
    hw = w / MM / 2
    new = {id(t) for t in made}
    out = []
    for t in board.GetTracks():
        if t.Type() != pcbnew.PCB_VIA_T or t.GetNetname() == net:
            continue
        vx, vy, r = t.GetPosition().x / MM, t.GetPosition().y / MM, t.GetWidth(pcbnew.F_Cu) / MM / 2
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            if a[2] != b[2] or math.dist(a[:2], b[:2]) < 1e-6:
                continue
            gap = _seg_dist((vx, vy), a, b) - r - hw
            if gap < clr - 1e-4:
                out.append(dict(net=net, layer=a[2], seg=[list(a[:2]), list(b[:2])], idx=i, nseg=len(pts) - 1,
                                where="pad-end" if i in (0, len(pts) - 2) else "mid", via_net=t.GetNetname(),
                                via_xy=[vx, vy], via_r=r, req=clr, gap=gap, short=clr - gap, laid_by_move=id(t) in new))
    LAST_DUMP[:] = out


def lay(board, net''',1)
s=s.replace('''    return made
''','''    if os.environ.get("BUNDLE_DUMP_REJECTS") == "1":
        _dump(board, net, nc, w, pts, made)
    return made
''')
open(p,'w').write(s)
p='router/bundle_finish/finish.py'
s=open(p).read()
s=s.replace('''            log({"net": net, "shift": d * sg, "moved": moved, "reach": r["reach"], "kept": ok, "worse": worse,''','''            if os.environ.get("BUNDLE_DUMP_REJECTS") == "1":
                from . import lay as _lm
                log({"net": net, "dump": [dict(x, cell=m.cell, kept=ok) for x in _lm.LAST_DUMP]})
            log({"net": net, "shift": d * sg, "moved": moved, "reach": r["reach"], "kept": ok, "worse": worse,''')
open(p,'w').write(s)
