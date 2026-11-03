p='router/fr_keepout/lane_ribbon_lay.py'
s=open(p).read()
old=s[s.index('            dp = [[tuple(u[0]), tuple(u[1])] for u in uw]'):s.index('            rec.update(laid=True, layer="F" if lay == pcbnew.F_Cu else "B", direct=True,')]
new='''            dpa = [[tuple(u[0]), tuple(u[1])] for u in uw]
            for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
                if valid(dpa, layer, skip, w, clr, accepted):
                    lay = layer; break
            if lay is not None:
                plan = [(k, lay) for k in range(len(uw))]
            else:   # the whole group does not fit on one layer: wire by wire, first layer that fits
                plan = []
                acc2 = {k_: list(v_) for k_, v_ in accepted.items()}
                for k in range(len(uw)):
                    for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
                        if valid([dpa[k]], layer, skip, w, clr, acc2):
                            plan.append((k, layer)); acc2.setdefault(layer, []).append(dpa[k]); break
                if not plan:
                    rec.update(laid=False, why="short_blocked"); groups_out.append(rec); continue
            for k, layer in plan:
                accepted.setdefault(layer, []).append(dpa[k])
            lay = plan[0][1]
            dp = [dpa[k] for k, _ in plan]
            for (k, ly) in plan:
                ne, fe, p, q = uw[k]
                pts = dpa[k]
                lanes_out.append(dict(net=p.GetNetname(), near=p.GetParentFootprint().GetReference() + "-" + p.GetNumber(),
                    far=q.GetParentFootprint().GetReference() + "-" + q.GetNumber(), w=w, clr=clr,
                    layer="F.Cu" if ly == pcbnew.F_Cu else "B.Cu", pts=[[round(x, 3), round(y, 3)] for x, y in pts], group=len(groups_out)))
                t = pcbnew.PCB_TRACK(board)
                t.SetStart(pcbnew.VECTOR2I(mm(pts[0][0]), mm(pts[0][1]))); t.SetEnd(pcbnew.VECTOR2I(mm(pts[1][0]), mm(pts[1][1])))
                t.SetWidth(mm(w)); t.SetLayer(ly); t.SetNetCode(p.GetNetCode()); board.Add(t)
                n_ = max(2, int(math.hypot(pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]) / G))
                for q_ in range(n_ + 1):
                    ii, jj = ridx(pts[0][0] + (pts[1][0] - pts[0][0]) * q_ / n_, pts[0][1] + (pts[1][1] - pts[0][1]) * q_ / n_)
                    paint(laid_masks[ly], ii, jj, 0, w + 2 * clr)
'''
s=s.replace(old,new,1)
s=s.replace('rec.update(laid=True, layer="F" if lay == pcbnew.F_Cu else "B", direct=True,','rec.update(laid=True, layer="F" if lay == pcbnew.F_Cu else "B", direct=True, laid_wires=len(plan),',1)
open(p,'w').write(s)
