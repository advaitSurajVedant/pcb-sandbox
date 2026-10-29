import re
p='router/core/ribbons.py'
s=open(p).read()
a=s.index("        # layer of each leg; via at the event stations")
b=s.index("        if not good:\n            ok_all = False")
new='''        net = pa[i].GetNetCode()
        w_iu = c.width_of(bd["nets"][i])
        evq = sorted(evs, key=lambda e: e[0])
        lastl = evq[-1][2] if evq else first
        attempts = [path]
        if LEGS and FIELD[0] is not None:
            attempts.append(None)   # rebuilt below from per-wire end legs
        for att, pth in enumerate(attempts):
            if pth is None:
                mid = [(q_, s_) for q_, s_ in path[1:-1] if sA - 1e-6 <= s_ <= P.len - sB + 1e-6]
                if len(mid) < 1:
                    break
                wmm = w_iu / MM
                clrmm, eclr = c.clr / MM, c.edge_clr / MM
                la_ = leg(FIELD[0], ACC, first, bd["nets"][i], path[0][0], mid[0][0], wmm, clrmm, eclr)
                lb_ = leg(FIELD[0], ACC, lastl, bd["nets"][i], mid[-1][0], path[-1][0], wmm, clrmm, eclr)
                if la_ is None or lb_ is None:
                    rep.setdefault("leg_none", 0)
                    rep["leg_none"] += 1
                    break
                pth = [(q_, 0.0) for q_ in la_[:-1]] + mid + [(q_, P.len) for q_ in lb_[1:]]
            cur = first
            legs, vlist = [], []
            qi = 0
            for (p0, s0), (p1, s1) in zip(pth, pth[1:]):
                if p0 != p1:
                    legs.append((cur, p0, p1))
                while qi < len(evq) and abs(s1 - evq[qi][0]) < 1e-5 and s1 > 0:
                    vlist.append(p1)
                    cur = evq[qi][2]
                    qi += 1
            newshapes, good = [], True
            fl = []
            for ly, p0, p1 in legs:
                a_, b_ = S.v(*p0), S.v(*p1)
                wn = why_not(c, pa[i], a_, b_, w_iu, LAY[ly], accepted + newshapes)
                if wn:
                    good = False
                    fl.append(dict(wire=i, why=wn.split(" ")[0].split("@")[0], hit=wn, layer=ly, at=len(newshapes),
                                   leg=[[round(p0[0], 2), round(p0[1], 2)], [round(p1[0], 2), round(p1[1], 2)]], att=att))
                    break
                newshapes.append((S.seg_shape(a_, b_, w_iu), net, LAY[ly]))
            if good:
                for vp_ in vlist:
                    pt = S.v(*vp_)
                    if not S.via_fits(c, pt, c.via_d, accepted + newshapes, net):
                        good = False
                        fl.append(dict(wire=i, why="via", hit="via", at=[round(vp_[0], 2), round(vp_[1], 2)], att=att))
                        break
                    sh = S.seg_shape(pt, pt, int(c.via_d))
                    newshapes += [(sh, net, pcbnew.F_Cu), (sh, net, pcbnew.B_Cu)]
            if good:
                if att:
                    rep["leg_laid"] = rep.get("leg_laid", 0) + 1
                break
            if att == len(attempts) - 1 or pth is None:
                rep.setdefault("fails", []).extend(fl)
            elif att == 0:
                rep.setdefault("fails0", []).extend(fl)
'''
s=s[:a]+new+s[b:]
s=s.replace("        if good:\n            for vp_ in vlist:\n                pt = S.v(*vp_)\n                if not S.via_fits(c, pt, c.via_d, accepted + newshapes, net):\n                    good = False\n                    rep.setdefault(\"fails\", []).append(dict(wire=i, why=\"via\", hit=\"via\", at=[round(vp_[0], 2), round(vp_[1], 2)]))\n                    break\n                sh = S.seg_shape(pt, pt, int(c.via_d))\n                newshapes += [(sh, net, pcbnew.F_Cu), (sh, net, pcbnew.B_Cu)]\n","")
s=s.replace("        accepted += newshapes\n","        accepted += newshapes\n        for ly, p0, p1 in legs:\n            ACC.append((ly, p0, p1, w_iu / MM / 2, bd['nets'][i]))\n")
s=s.replace("ASTAR = True","ASTAR = True\nLEGS = True\nACC = []")
s=s.replace("import ribpath as RP  # noqa: E402","import ribpath as RP  # noqa: E402\nfrom ribleg import leg  # noqa: E402")
open(p,'w').write(s)
