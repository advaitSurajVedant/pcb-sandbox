import json, numpy as np, math
src = json.load(open("runs/builder/e238x/plan/plan.json"))["bundles"]
ws = [w for w in src if w["bundle"] == 0]
for end, rev in (("ends_a", False), ("ends_b", True)):
    es = [tuple(w[end][0]) for w in ws]
    c = np.mean(es, 0)
    for o in ((0,-1),(0,1),(-1,0),(1,0)):
        o = np.array(o, float)
        out = []
        for w in ws:
            pts = w["dpts"][::-1] if rev else w["dpts"]
            ds = [float(np.dot(np.array(p[:2]) - c, o)) for p in pts]
            lay = set(int(p[2]) for p in pts[: next((k for k, d in enumerate(ds) if d >= 4), len(pts))])
            out.append((round(max(ds), 1), sorted(lay)))
        print(end, tuple(o), out[:3])
import sys; sys.path.insert(0, ".")
import router.core.spine as SP
for end, nm in (("ends_a", "A"), ("ends_b", "B")):
    es = [tuple(w[end][0]) for w in ws]
    c = tuple(np.mean(es, 0))
    o = (0, 1) if nm == "A" else (0, -1)
    print(nm, SP.de_legs(ws, nm, es, c, o, list(range(len(ws))), [0, 1]) is not None, [len(w["dpts"]) for w in ws][:3])
