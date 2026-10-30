"""E241 arm DE (informational): designer wires near each bus end: layer of each wire's first 8 mm and vias in it"""
import json, math
src = json.load(open("runs/builder/e238x/plan/plan.json"))["bundles"]
for g in range(0, 9):
    ws = [w for w in src if w["bundle"] == g]
    if not ws or not ws[0].get("dpts"):
        print("bus", g, "no dpts"); continue
    res = []
    for end, rev in (("ends_a", False), ("ends_b", True)):
        lay, nv = [0, 0], 0
        for w in ws:
            e = w[end][0]
            pts = w["dpts"][::-1] if rev else w["dpts"]
            first = None
            for p in pts:
                if math.dist(p[:2], e) < 8:
                    lay[int(p[2])] += 1
            nv += sum(1 for p, q in zip(pts, pts[1:]) if p[2] != q[2] and math.dist(p[:2], e) < 8)
        res.append((lay, nv))
    print("bus", g, "n", len(ws), "A(layer0/1 pts, vias<8mm)", res[0], "B", res[1])
