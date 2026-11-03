p='router/fr_keepout/lane_ribbon_lay.py'
s=open(p).read()
s=s.replace('/ (1.0 if E318 else 0.35)','/ (0.5 if E318 else 0.35)',1)
old='''                    for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
                        if valid([dpa[k]], layer, skip, w, clr, acc2):
                            plan.append((k, layer)); acc2.setdefault(layer, []).append(dpa[k]); break
'''
new='''                    a_, b_ = dpa[k][0], dpa[k][-1]
                    mx, my = (a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2
                    ln = math.hypot(b_[0] - a_[0], b_[1] - a_[1]) or 1e-9
                    nx_, ny_ = -(b_[1] - a_[1]) / ln, (b_[0] - a_[0]) / ln
                    cands = [[a_, b_], [a_, (a_[0], b_[1]), b_], [a_, (b_[0], a_[1]), b_]]
                    for off in (0.8, 1.6, 2.4, 3.2, 4.8):
                        for sg in (1, -1):
                            cands.append([a_, (mx + sg * off * nx_, my + sg * off * ny_), b_])
                    done_ = False
                    for cand in cands:
                        for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
                            if valid([cand], layer, skip, w, clr, acc2):
                                dpa[k] = cand; plan.append((k, layer)); acc2.setdefault(layer, []).append(cand); done_ = True; break
                        if done_:
                            break
'''
assert old in s
s=s.replace(old,new,1)
old2=s[s.index('                t = pcbnew.PCB_TRACK(board)\n                t.SetStart(pcbnew.VECTOR2I(mm(pts[0][0])'):s.index('            rec.update(laid=True, layer="F" if lay == pcbnew.F_Cu else "B", direct=True')]
new2='''                for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
                    t = pcbnew.PCB_TRACK(board)
                    t.SetStart(pcbnew.VECTOR2I(mm(x1), mm(y1))); t.SetEnd(pcbnew.VECTOR2I(mm(x2), mm(y2)))
                    t.SetWidth(mm(w)); t.SetLayer(ly); t.SetNetCode(p.GetNetCode()); board.Add(t)
                    n_ = max(2, int(math.hypot(x2 - x1, y2 - y1) / G))
                    for q_ in range(n_ + 1):
                        ii, jj = ridx(x1 + (x2 - x1) * q_ / n_, y1 + (y2 - y1) * q_ / n_)
                        paint(laid_masks[ly], ii, jj, 0, w + 2 * clr)
'''
s=s.replace(old2,new2,1)
s=s.replace("length_mm=round(sum(math.hypot(d_[1][0] - d_[0][0], d_[1][1] - d_[0][1]) for d_ in dp), 1))","length_mm=round(sum(math.hypot(b2_[0] - a2_[0], b2_[1] - a2_[1]) for d_ in dp for a2_, b2_ in zip(d_, d_[1:])), 1))",1)
open(p,'w').write(s)
