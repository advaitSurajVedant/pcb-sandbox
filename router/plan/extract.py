"""Board -> plain dict for the traffic planner (needs pcbnew; run with /usr/bin/python3).

Returns: bbox, w, clr, via_d, pads (rect, layers, net, ref), conns (net, a, b with x,y,layers,ref,uuid), zone_nets.
Connections = minimum spanning tree over each net's pads (ratsnest of the unrouted board); nets with a copper zone
are listed in zone_nets (their pads join the pour) and get no connections.
"""
import math

import pcbnew

MM = 1e6


def extract(path):
    b = pcbnew.LoadBoard(path)
    ds = b.GetDesignSettings()
    nc = ds.m_NetSettings.GetDefaultNetclass()
    w = max(ds.m_TrackMinWidth, 1) / MM
    clr = max(nc.GetClearance(), ds.m_MinClearance) / MM
    via_d = max(ds.m_ViasMinSize, nc.GetViaDiameter()) / MM
    ec = b.GetBoardEdgesBoundingBox()
    bbox = [ec.GetLeft() / MM, ec.GetTop() / MM, ec.GetRight() / MM, ec.GetBottom() / MM]
    pads, byNet = [], {}
    for fp in b.GetFootprints():
        for pd in fp.Pads():
            bb = pd.GetBoundingBox()
            tht = pd.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH)
            f, k = pd.IsOnLayer(pcbnew.F_Cu), pd.IsOnLayer(pcbnew.B_Cu)
            lay = [0, 1] if (tht or (f and k)) else ([0] if f else ([1] if k else []))
            p = pd.GetPosition()
            r = dict(rect=[bb.GetLeft() / MM, bb.GetTop() / MM, bb.GetRight() / MM, bb.GetBottom() / MM], layers=lay,
                     net=pd.GetNetname(), ref=fp.GetReference(), x=p.x / MM, y=p.y / MM, uuid=pd.m_Uuid.AsString())
            if lay:
                pads.append(r)
                if pd.GetNetCode() > 0:
                    byNet.setdefault(pd.GetNetname(), []).append(r)
    zone_nets, areas = set(), []
    for z in b.Zones():
        bb = z.GetBoundingBox()
        r = [bb.GetLeft() / MM, bb.GetTop() / MM, bb.GetRight() / MM, bb.GetBottom() / MM]
        if z.GetIsRuleArea():
            if z.GetDoNotAllowTracks():
                areas.append(dict(rect=r, layers=[0 if l == pcbnew.F_Cu else 1 for l in z.GetLayerSet().Seq()
                                                  if l in (pcbnew.F_Cu, pcbnew.B_Cu)]))
        elif z.GetNetname():
            zone_nets.add(z.GetNetname())
    tracks = sum(1 for _ in b.GetTracks())
    conns = []
    for net, ps in byNet.items():
        if net in zone_nets or len(ps) < 2:
            continue
        inT, d = {0}, [math.inf] * len(ps)
        par = [0] * len(ps)
        for j in range(1, len(ps)):
            d[j] = math.hypot(ps[j]["x"] - ps[0]["x"], ps[j]["y"] - ps[0]["y"])
        while len(inT) < len(ps):
            j = min((i for i in range(len(ps)) if i not in inT), key=lambda i: d[i])
            inT.add(j)
            conns.append(dict(net=net, a=ps[par[j]], b=ps[j]))
            for i in range(len(ps)):
                if i not in inT:
                    dd = math.hypot(ps[j]["x"] - ps[i]["x"], ps[j]["y"] - ps[i]["y"])
                    if dd < d[i]:
                        d[i], par[i] = dd, j
    return dict(bbox=bbox, w=w, clr=clr, via_d=via_d, pads=pads, areas=areas, conns=conns,
                zone_nets=sorted(zone_nets), tracks=tracks)
