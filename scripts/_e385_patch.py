p='scripts/section_route3.py'
s=open(p).read()
def rep(a,b):
    global s
    assert a in s, a[:40]
    s=s.replace(a,b,1)
rep('s2','s3') if False else None
s=s.replace('"s2"','"s3"').replace('s2work','s3work').replace('s2.md','s3.md').replace('E385 step 2','E385 step 3')
# merge with clip + dedup
i=s.index('def merge('); j=s.index('def add_keepouts')
new_merge='''def merge(lifted, src_board, nets, dst, box):
    """lifted board + the copper of `nets` from src_board clipped to box; segments already there are not added twice."""
    b = pcbnew.LoadBoard(str(lifted))
    r = pcbnew.LoadBoard(str(src_board))
    have = set()
    for t in b.GetTracks():
        if t.GetClass() == "PCB_TRACK":
            a, c = t.GetStart(), t.GetEnd()
            have.add((t.GetNetname(), t.GetLayer(), *sorted([(a.x // 2000, a.y // 2000), (c.x // 2000, c.y // 2000)])))
    n = 0
    for t in r.GetTracks():
        if t.GetNetname() not in nets:
            continue
        net = b.FindNet(t.GetNetname())
        if net is None:
            continue
        if t.GetClass() == "PCB_VIA":
            p = t.GetPosition()
            if not inside(pcbnew.ToMM(p.x), pcbnew.ToMM(p.y), box):
                continue
            v = pcbnew.PCB_VIA(b)
            v.SetPosition(p); v.SetViaType(t.GetViaType())
            v.SetLayerPair(t.TopLayer(), t.BottomLayer())
            v.SetWidth(t.GetWidth()); v.SetDrill(t.GetDrill()); v.SetNet(net)
            b.Add(v)
        elif t.GetClass() == "PCB_TRACK":
            a, c = t.GetStart(), t.GetEnd()
            cl = S.clip((pcbnew.ToMM(a.x), pcbnew.ToMM(a.y), pcbnew.ToMM(c.x), pcbnew.ToMM(c.y), 0, 0), *box)
            if cl is None or math.hypot(cl[2] - cl[0], cl[3] - cl[1]) < 1e-4:
                continue
            A_, C_ = pcbnew.VECTOR2I(mm(cl[0]), mm(cl[1])), pcbnew.VECTOR2I(mm(cl[2]), mm(cl[3]))
            key = (t.GetNetname(), t.GetLayer(), *sorted([(A_.x // 2000, A_.y // 2000), (C_.x // 2000, C_.y // 2000)]))
            if key in have:
                continue
            v = pcbnew.PCB_TRACK(b)
            v.SetStart(A_); v.SetEnd(C_); v.SetLayer(t.GetLayer()); v.SetWidth(t.GetWidth())
            v.SetNet(net)
            b.Add(v)
        else:
            continue
        n += 1
    pcbnew.SaveBoard(str(dst), b)
    F._sidecars(lifted, dst)
    return n


'''
s=s[:i]+new_merge+s[j:]
rep('    text, nl = add_keepouts(text, box)\n','')
rep('def run_fr(dsn, ses, minima, inp, out, extra, work, lifted, nets):','def run_fr(dsn, ses, minima, inp, out, extra, work, lifted, nets, box, fr_s):')
rep('f"--router.job_timeout={base._hms(FR_S)}"','f"--router.job_timeout={base._hms(fr_s)}"')
rep('timeout=FR_S + 30','timeout=fr_s + 20')
rep('merge(lifted, imp, nets, out)','merge(lifted, imp, nets, out, box)')
rep('MARGIN, RING, VIA_B, FR_S = 1.0, 0.5, 200, 40','MARGIN, RING, VIA_B = 1.0, 0.5, 200\nMAXNETS = 10')
open(p,'w').write(s)
