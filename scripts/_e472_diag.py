# exec'd at the end of e472_s1.py when E472_DIAG is set: identity of the nearest obstacle at the unlaid bundles' fan ends
for z in board.Zones():
    if z.GetIsRuleArea():
        bb_ = z.GetBoundingBox()
        print("RULEAREA", z.GetDoNotAllowTracks(), [round(mm(v), 1) for v in (bb_.GetLeft(), bb_.GetTop(), bb_.GetRight(), bb_.GetBottom())], [board.GetLayerName(l_) for l_ in z.GetLayerSet().Seq()][:4])
for bb in B:
    if "polys" in bb: continue
    for e in "ab":
        eg = end_geom(bb, e, FL); C = eg["C"]
        near = []
        for p in pads:
            x0, y0, x1, y1 = pbox[id(p)]
            dx = max(x0 - C[0], 0, C[0] - x1); dy = max(y0 - C[1], 0, C[1] - y1)
            near.append((round(math.hypot(dx, dy), 2), p.GetParentFootprint().GetReference() + "." + p.GetNumber(), p.GetNetname(), p.IsOnLayer(FL), p.IsOnLayer(BL)))
        near.sort()
        r_, c_ = cell(*C)
        print("OBST", e, [round(v, 1) for v in C], "edge/ra", bool(M["edge_raw"][r_, c_]), bool(M["ra"][r_, c_]), near[:3])
