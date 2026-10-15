"""Run with /usr/bin/python3 (pcbnew). argv: board.kicad_pcb required.json [input.kicad_pcb].
Prints one JSON line: total MST length (mm) of the required groups, crossing count between connection lines of
different groups, footprint bounding-box overlaps (pairs) and parts outside the board bbox.
Overlaps present in the input board (if given) are subtracted."""
import json
import sys

import pcbnew

MM = 1e6


def load(path):
    b = pcbnew.LoadBoard(path)
    fps = {str(fp.m_Uuid.AsString()): fp for fp in b.GetFootprints()}
    return b, fps


def overlaps(fps):
    boxes = {}
    for u, fp in fps.items():
        cy = fp.GetCourtyard(fp.GetLayer())
        if cy.OutlineCount():
            bb = cy.BBox()
        else:
            bb = pcbnew.BOX2I()
            for pd in fp.Pads():
                bb.Merge(pd.GetBoundingBox())
        boxes[u] = (bb.GetLeft(), bb.GetTop(), bb.GetRight(), bb.GetBottom())
    keys = sorted(boxes)
    out = set()
    for i, a in enumerate(keys):
        A = boxes[a]
        for c in keys[i + 1:]:
            B = boxes[c]
            if A[0] < B[2] and B[0] < A[2] and A[1] < B[3] and B[1] < A[3]:
                out.add((a, c))
    return out, boxes


def seg_cross(p, q, r, s):
    def o(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    return o(p, q, r) * o(p, q, s) < 0 and o(r, s, p) * o(r, s, q) < 0


def mst(pts):
    n = len(pts)
    if n < 2:
        return []
    inn, edges = {0}, []
    while len(inn) < n:
        best = None
        for i in inn:
            for j in range(n):
                if j not in inn:
                    d = (pts[i][0] - pts[j][0]) ** 2 + (pts[i][1] - pts[j][1]) ** 2
                    if best is None or d < best[0]:
                        best = (d, i, j)
        inn.add(best[2])
        edges.append((pts[best[1]], pts[best[2]], best[0] ** 0.5))
    return edges


def main():
    b, fps = load(sys.argv[1])
    groups = json.load(open(sys.argv[2]))["groups"]
    total, segs = 0.0, []
    for gi, g in enumerate(groups):
        pts = []
        for k in g:
            u, _ref, pad, _pos = k.split("|")
            fp = fps.get(u)
            if fp is None:
                continue
            for p in fp.Pads():
                if p.GetNumber() == pad:
                    c = p.GetPosition()
                    pts.append((c.x / MM, c.y / MM))
                    break
        for a, c, d in mst(pts):
            total += d
            segs.append((gi, a, c))
    cross = 0
    for i in range(len(segs)):
        for j in range(i + 1, len(segs)):
            if segs[i][0] != segs[j][0] and seg_cross(segs[i][1], segs[i][2], segs[j][1], segs[j][2]):
                cross += 1
    ov, boxes = overlaps(fps)
    if len(sys.argv) > 3:
        _, f0 = load(sys.argv[3])
        ov -= overlaps(f0)[0]
    bb = b.GetBoardEdgesBoundingBox()
    out = sum(1 for u, x in boxes.items() if x[0] < bb.GetLeft() or x[1] < bb.GetTop() or x[2] > bb.GetRight() or x[3] > bb.GetBottom())
    print(json.dumps({"len_mm": round(total, 1), "cross": cross, "new_overlaps": len(ov), "outside": out}))


main()
