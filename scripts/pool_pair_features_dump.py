"""pcbnew worker (run with /usr/bin/python3). usage: pool_pair_features_dump.py <job.json> <out.json>
job: list of key/path dicts. Writes per key: edge bbox, area (mm2), parts (ref, side, courtyard bbox or null),
pads (ref, net, x, y, layers: 0 = front copper, 1 = back copper; THT pads both). Millimetres."""
import json
import sys

import pcbnew

MM = 1e6


def bbox_of(box):
    return [box.GetLeft() / MM, box.GetTop() / MM, box.GetRight() / MM, box.GetBottom() / MM]


def dump(path):
    b = pcbnew.LoadBoard(path)
    edge = bbox_of(b.GetBoardEdgesBoundingBox())
    parts, pads = [], []
    for fp in b.GetFootprints():
        back = fp.GetLayer() == pcbnew.B_Cu
        cy = None
        for lay in (pcbnew.F_CrtYd, pcbnew.B_CrtYd):
            try:
                o = fp.GetCourtyard(lay)
                if o.OutlineCount() > 0:
                    cy = bbox_of(o.BBox())
                    break
            except Exception:
                pass
        parts.append({"ref": fp.GetReference(), "side": 1 if back else 0, "bbox": cy})
        for p in fp.Pads():
            c = p.GetPosition()
            ls = []
            if p.IsOnLayer(pcbnew.F_Cu):
                ls.append(0)
            if p.IsOnLayer(pcbnew.B_Cu):
                ls.append(1)
            pads.append({"ref": fp.GetReference(), "net": p.GetNetname(), "x": c.x / MM, "y": c.y / MM, "layers": ls})
    return {"edge": edge, "area": (edge[2] - edge[0]) * (edge[3] - edge[1]), "parts": parts, "pads": pads}


def main():
    jobs = json.load(open(sys.argv[1]))
    out = {}
    for j in jobs:
        try:
            out[j["key"]] = dump(j["path"])
        except Exception as e:
            out[j["key"]] = {"error": str(e)[:200]}
    json.dump(out, open(sys.argv[2], "w"))


main()
