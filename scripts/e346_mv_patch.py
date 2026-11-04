p = 'router/fr_keepout/e340_replay_lay.py'
s = open(p).read()
n = 0
def rep(s, a, b):
    global n
    assert a in s, a[:60]
    n += 1
    return s.replace(a, b, 1)
s = rep(s, '''        if len(pieces) > 2:
            fail("multivia"); continue''', '''        if len(pieces) > 2 and os.environ.get("E346_MULTIVIA") != "1":
            fail("multivia"); continue''')
s = rep(s, '''        if arm == "P":
            # E344''', '''        if arm == "P" and len(pieces) > 2:
            pass  # E346 multivia: designer pieces laid as they are
        elif arm == "P":
            # E344''')
s = rep(s, '''        if good and vs:
            v = vs[0]
            if any(nc_ != p.GetNetCode() and l_ < v[0] < r_ and t_ < v[1] < b_ for (l_, r_, t_, b_, nc_) in pad_boxes):
                fail("via_pad"); good = False
            elif any(math.hypot(v[0] - v2[0], v[1] - v2[1]) < vc - 0.03 for v2 in vias_g):
                fail("via_via"); good = False''', '''        for v in (vs if good else []):
            if any(nc_ != p.GetNetCode() and l_ < v[0] < r_ and t_ < v[1] < b_ for (l_, r_, t_, b_, nc_) in pad_boxes):
                fail("via_pad"); good = False; break
            elif any(math.hypot(v[0] - v2[0], v[1] - v2[1]) < vc - 0.03 for v2 in vias_g):
                fail("via_via"); good = False; break''')
s = rep(s, '''        if len(pieces) == 2:
            wd.update(pts2=pieces[1][0], layer2=pieces[1][1], via=vs[0])
            vias_g.append(vs[0])
''', '''        if len(pieces) >= 2:
            wd.update(pts2=pieces[1][0], layer2=pieces[1][1], via=vs[0])
            vias_g.extend(vs)
        if len(pieces) > 2:
            wd["more"] = [(pieces[i][0], pieces[i][1], vs[i - 1]) for i in range(2, len(pieces))]
''')
open(p, 'w').write(s)
p = 'router/fr_keepout/lane_ribbon_lay.py'
s = open(p).read()
s = rep(s, '''                lanes_out.append(ent)
                for sp_, sl_ in segs_:''', '''                for mp_, ml_, mv_ in wd_.get("more", []):
                    accepted.setdefault(ml_, []).append(mp_)
                    segs_.append((mp_, ml_))
                    via_ = pcbnew.PCB_VIA(board)
                    via_.SetPosition(pcbnew.VECTOR2I(mm(mv_[0]), mm(mv_[1]))); via_.SetWidth(mm(vd)); via_.SetDrill(mm(vdrill))
                    via_.SetNetCode(p.GetNetCode()); via_.SetViaType(pcbnew.VIATYPE_THROUGH); via_.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
                    board.Add(via_)
                lanes_out.append(ent)
                for sp_, sl_ in segs_:''')
open(p, 'w').write(s)
print("ok", n)
