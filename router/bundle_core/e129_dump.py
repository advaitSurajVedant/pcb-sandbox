"""E129 (measure only, default off): PCB_E129_DUMP=<file> appends one JSON line per dropped ribbon connection and per
failed stub tail with its first clearance conflict. Changes no routing."""
import json
import os

from router.fr_keepout.lanes import seg_rect, seg_seg


def first_conflict(ck, d, poly, layer, net, exempt=()):
    x0, y0, x1, y1 = ck.bbox
    r = ck.w / 2 + ck.c
    npad = len(d["obstacles"])
    for p in poly:
        if not (x0 + ck.gap <= p[0] <= x1 - ck.gap and y0 + ck.gap <= p[1] <= y1 - ck.gap):
            return {"type": "edge", "dist": None, "rule": ck.gap, "at": p}
    for a, b in zip(poly, poly[1:]):
        for i, (rect, ly) in enumerate(ck.pads):
            if ly and layer not in ly:
                continue
            if any(rect[0] - 1e-3 <= e[0] <= rect[2] + 1e-3 and rect[1] - 1e-3 <= e[1] <= rect[3] + 1e-3 for e in exempt):
                continue
            dd = seg_rect(a, b, rect)
            if dd < r:
                if i >= npad:
                    return {"type": "padvia", "item_net": None, "dist": dd, "rule": r, "at": a}
                onet = d["obst_net"][i] if d.get("obst_net") and i < len(d["obst_net"]) else None
                return {"type": "pad", "item_net": onet, "same_net": onet == net, "dist": dd, "rule": r, "at": a}
        for rect, ly in ck.keep:
            if layer in ly and seg_rect(a, b, rect) < ck.w / 2:
                return {"type": "keepout", "dist": seg_rect(a, b, rect), "rule": ck.w / 2, "at": a}
        for e in ck.edges:
            dd = seg_seg(a, b, (e[0], e[1]), (e[2], e[3]))
            if dd < ck.gap:
                return {"type": "edge", "dist": dd, "rule": ck.gap, "at": a}
        for c, e, onet in ck.kept.get(layer, ()):
            need = ck.w + ck.c if onet != net else ck.w
            dd = seg_seg(a, b, c, e)
            if dd < need - 1e-6:
                return {"type": "track", "item_net": onet, "same_net": onet == net, "dist": dd, "rule": need, "at": a}
    return {"type": "none"}


def dump(kind, conn, ck, poly, layer, net, exempt=()):
    f = os.environ.get("PCB_E129_DUMP")
    if not f:
        return
    rec = first_conflict(ck, ck.dref, poly, layer, net, exempt)
    rec.update({"kind": kind, "conn": conn, "net": net, "layer": layer})
    with open(f, "a") as fh:
        fh.write(json.dumps(rec) + "\n")
