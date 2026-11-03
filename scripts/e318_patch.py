import re
p='router/fr_keepout/lane_ribbon_lay.py'
s=open(p).read()
s=s.replace('MIN_RUN = 2.0\n','MIN_RUN = 2.0\nSHORT = __import__("os").environ.get("E318_SHORT", "") == "1"   # E318: short groups are laid as direct pin-to-pin lanes\n',1)
# site 1 and 2
s=s.replace('''        if D < 1e-6:
            rec.update(laid=False, why="run_short"); groups_out.append(rec); continue
''','''        direct = False
        if D < 1e-6:
            if not SHORT:
                rec.update(laid=False, why="run_short"); groups_out.append(rec); continue
            direct = True; ux = uy = 0.0
''',1)
s=s.replace('''        if t_e - t_s < MIN_RUN:
            rec.update(laid=False, why="run_short"); groups_out.append(rec); continue
        skip = {u[2].GetNetCode() for u in uw}
        path = lay = None
        for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
''','''        if t_e - t_s < MIN_RUN:
            if not SHORT:
                rec.update(laid=False, why="run_short"); groups_out.append(rec); continue
            direct = True
        skip = {u[2].GetNetCode() for u in uw}
        path = lay = None
        if direct:
            dp = [[tuple(u[0]), tuple(u[1])] for u in uw]
            for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
                if valid(dp, layer, skip, w, clr, accepted):
                    lay = layer; break
            if lay is None:
                rec.update(laid=False, why="short_blocked"); groups_out.append(rec); continue
            other = pcbnew.B_Cu if lay == pcbnew.F_Cu else pcbnew.F_Cu
            accepted.setdefault(lay, []).extend(dp)
            for k, (ne, fe, p, q) in enumerate(uw):
                pts = dp[k]
                lanes_out.append(dict(net=p.GetNetname(), near=p.GetParentFootprint().GetReference() + "-" + p.GetNumber(),
                    far=q.GetParentFootprint().GetReference() + "-" + q.GetNumber(), w=w, clr=clr,
                    layer="F.Cu" if lay == pcbnew.F_Cu else "B.Cu", pts=[[round(x, 3), round(y, 3)] for x, y in pts], group=len(groups_out)))
                t = pcbnew.PCB_TRACK(board)
                t.SetStart(pcbnew.VECTOR2I(mm(pts[0][0]), mm(pts[0][1]))); t.SetEnd(pcbnew.VECTOR2I(mm(pts[1][0]), mm(pts[1][1])))
                t.SetWidth(mm(w)); t.SetLayer(lay); t.SetNetCode(p.GetNetCode()); board.Add(t)
                n_ = max(2, int(math.hypot(pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]) / G))
                for q_ in range(n_ + 1):
                    ii, jj = ridx(pts[0][0] + (pts[1][0] - pts[0][0]) * q_ / n_, pts[0][1] + (pts[1][1] - pts[0][1]) * q_ / n_)
                    paint(laid_masks[lay], ii, jj, 0, w + 2 * clr)
            rec.update(laid=True, layer="F" if lay == pcbnew.F_Cu else "B", direct=True,
                       length_mm=round(sum(math.hypot(d_[1][0] - d_[0][0], d_[1][1] - d_[0][1]) for d_ in dp), 1))
            groups_out.append(rec); continue
        for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
''',1)
open(p,'w').write(s)
