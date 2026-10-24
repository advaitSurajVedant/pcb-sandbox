"""Read a board into planner input (needs pcbnew: system python3). Connections are a per-net minimum spanning
tree over pad centres (a proxy until the Referee's required-connection lists are readable from eval/)."""
import json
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


def required_path(board_id, root=None):
    """Frozen required-connection list of a suite board (read-only), or None."""
    from pathlib import Path
    root = Path(root) if root else Path(__file__).resolve().parents[2]
    for suite in ("dev-v2-rs", "place-v2-rs"):
        p = root / "eval/suites/rs" / suite / board_id / "input.required.json"
        if p.exists():
            return p
    return None


def required_conns(groups, padmap):
    """groups: pad-key clusters 'uuid|ref|num|x,y' (um, footprint frame). padmap: (ref, num) -> [(x_um, y_um, net,
    px_mm, py_mm)]. Returns conns: per cluster an MST over its pad centres."""
    out = []
    for gi, cl in enumerate(groups):
        pts = []
        for k in cl:
            _, ref, num, pos = k.split("|")
            cands = padmap.get((ref, num), [])
            if not cands:
                continue
            fx, fy = (int(v) for v in pos.split(","))
            c = min(cands, key=lambda t: abs(t[0] - fx) + abs(t[1] - fy))
            pts.append((c[3], c[4], c[2]))
        for k, (i, j) in enumerate(mst_pairs(pts)):
            out.append({"id": f"g{gi}#{k}", "net": pts[i][2], "a": pts[i][:2], "b": pts[j][:2]})
    return out


def load(path, required=None):
    """Return dict: conns, bbox (mm), width, clearance, obstacles [(rect, layer_names or None)], segments
    [(x1,y1,x2,y2,width,layer)], edges [(x1,y1,x2,y2)], keepouts [(rect, layers)]. `required`: path of an
    input.required.json; connections come from its clusters, else a per-net MST proxy."""
    b = pcbnew.LoadBoard(str(path))
    padmap = defaultdict(list)
    for fp in b.GetFootprints():
        for pd in fp.Pads():
            r = pd.GetFPRelativePosition()
            p = pd.GetPosition()
            padmap[(fp.GetReference(), pd.GetNumber())].append(
                (int(round(r.x / 1e3)), int(round(r.y / 1e3)), pd.GetNetname(), p.x / NM, p.y / NM))
    nets = defaultdict(list)
    obst, obst_ref, obst_net = [], [], []
    for fp in b.GetFootprints():
        for pd in fp.Pads():
            p = pd.GetPosition()
            bb = pd.GetBoundingBox()
            smd = pd.GetAttribute() in (pcbnew.PAD_ATTRIB_SMD, pcbnew.PAD_ATTRIB_CONN)
            layers = [b.GetLayerName(l) for l in pd.GetLayerSet().Seq() if pcbnew.IsCopperLayer(l)] if smd else None
            if smd and not layers:
                layers = [b.GetLayerName(pd.GetLayer())]
            obst.append(((bb.GetLeft() / NM, bb.GetTop() / NM, bb.GetRight() / NM, bb.GetBottom() / NM), layers))
            obst_ref.append(fp.GetReference())
            obst_net.append(pd.GetNetname())
            n = pd.GetNetname()
            if n:
                nets[n].append((p.x / NM, p.y / NM, pd.GetNumber()))
    conns = []
    if required:
        conns = required_conns(json.loads(open(required).read())["groups"], padmap)
    else:
        for n, pts in nets.items():
            for k, (i, j) in enumerate(mst_pairs(pts)):
                conns.append({"id": f"{n}#{k}", "net": n, "a": pts[i][:2], "b": pts[j][:2]})
    segs = []
    for t in b.GetTracks():
        if t.GetClass() == "PCB_TRACK":
            a, e = t.GetStart(), t.GetEnd()
            segs.append((a.x / NM, a.y / NM, e.x / NM, e.y / NM, t.GetWidth() / NM, b.GetLayerName(t.GetLayer())))
    edges = []
    for d in b.GetDrawings():
        if d.GetClass() == "PCB_SHAPE" and d.GetLayer() == pcbnew.Edge_Cuts:
            bb = d.GetBoundingBox()
            if d.GetShape() == pcbnew.SHAPE_T_SEGMENT:
                a, e = d.GetStart(), d.GetEnd()
                edges.append((a.x / NM, a.y / NM, e.x / NM, e.y / NM))
            else:
                l, t_, r, bt = (bb.GetLeft() / NM, bb.GetTop() / NM, bb.GetRight() / NM, bb.GetBottom() / NM)
                edges += [(l, t_, r, t_), (r, t_, r, bt), (r, bt, l, bt), (l, bt, l, t_)]
    keep = []
    for z in b.Zones():
        if z.GetIsRuleArea() and z.GetDoNotAllowTracks():
            bb = z.GetBoundingBox()
            ls = [b.GetLayerName(l) for l in z.GetLayerSet().Seq()]
            keep.append(((bb.GetLeft() / NM, bb.GetTop() / NM, bb.GetRight() / NM, bb.GetBottom() / NM), ls))
    bb = b.GetBoardEdgesBoundingBox()
    box = (bb.GetLeft() / NM, bb.GetTop() / NM, bb.GetRight() / NM, bb.GetBottom() / NM)
    ds = b.GetDesignSettings()
    nc = ds.m_NetSettings.GetDefaultNetclass()
    w = nc.GetTrackWidth() / NM or 0.2
    c = nc.GetClearance() / NM or 0.2
    netcls = {}
    for n in {c["net"] for c in conns}:
        k = ds.m_NetSettings.GetEffectiveNetClass(n)
        netcls[n] = (k.GetTrackWidth() / NM or w, k.GetClearance() / NM or c)
    return {"netcls": netcls, "conns": conns, "bbox": box, "width": w, "clearance": c, "obstacles": obst, "obst_ref": obst_ref, "obst_net": obst_net,
            "segments": segs, "edges": edges, "keepouts": keep}
