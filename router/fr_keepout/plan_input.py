"""Read a board into planner input (needs pcbnew: system python3). Connections are a per-net minimum spanning
tree over pad centres (a proxy until the Referee's required-connection lists are readable from eval/)."""
import math
from collections import defaultdict

import pcbnew

NM = 1e6


def mst_pairs(pts):
    """Prim over [(x, y, tag)] -> [(i, j)]."""
    n = len(pts)
    if n < 2:
        return []
    inT = [False] * n
    best = [(math.inf, -1)] * n
    best[0] = (0.0, -1)
    out = []
    for _ in range(n):
        u = min((i for i in range(n) if not inT[i]), key=lambda i: best[i][0])
        inT[u] = True
        if best[u][1] >= 0:
            out.append((best[u][1], u))
        for v in range(n):
            if not inT[v]:
                d = math.hypot(pts[u][0] - pts[v][0], pts[u][1] - pts[v][1])
                if d < best[v][0]:
                    best[v] = (d, u)
    return out


def load(path):
    """Return dict: conns, bbox (mm), width, clearance, obstacles [(rect, layer_names or None)]."""
    b = pcbnew.LoadBoard(str(path))
    nets = defaultdict(list)
    obst = []
    for fp in b.GetFootprints():
        for pd in fp.Pads():
            p = pd.GetPosition()
            bb = pd.GetBoundingBox()
            smd = pd.GetAttribute() in (pcbnew.PAD_ATTRIB_SMD, pcbnew.PAD_ATTRIB_CONN)
            layers = [b.GetLayerName(pd.GetLayer())] if smd else None
            obst.append(((bb.GetLeft() / NM, bb.GetTop() / NM, bb.GetRight() / NM, bb.GetBottom() / NM), layers))
            n = pd.GetNetname()
            if n:
                nets[n].append((p.x / NM, p.y / NM, pd.GetNumber()))
    conns = []
    for n, pts in nets.items():
        for k, (i, j) in enumerate(mst_pairs(pts)):
            conns.append({"id": f"{n}#{k}", "net": n, "a": pts[i][:2], "b": pts[j][:2]})
    bb = b.GetBoardEdgesBoundingBox()
    box = (bb.GetLeft() / NM, bb.GetTop() / NM, bb.GetRight() / NM, bb.GetBottom() / NM)
    ds = b.GetDesignSettings()
    nc = ds.m_NetSettings.GetDefaultNetclass()
    w = nc.GetTrackWidth() / NM or 0.2
    c = nc.GetClearance() / NM or 0.2
    return {"conns": conns, "bbox": box, "width": w, "clearance": c, "obstacles": obst}
