p='scripts/e403_plan.py'
s=open(p).read()
s=s.replace('''rows, t0, tot, totmm = [], time.time(), 0, 0.0''','''rows, t0, tot, totmm = [], time.time(), 0, 0.0
plan_segs = []


def simplify(ij):
    pts = [(x0 + j * G, y0 + i * G) for i, j in ij]
    out = [pts[0]]
    for k in range(1, len(pts) - 1):
        a, c, d = out[-1], pts[k], pts[k + 1]
        if abs((c[0] - a[0]) * (d[1] - c[1]) - (c[1] - a[1]) * (d[0] - c[0])) > 1e-6:
            out.append(c)
    out.append(pts[-1])
    return out''')
s=s.replace('''    mm = sum(len(ij) for n, ij in got) * G''','''    for n, ij in got:
        if len(ij) < 2:
            continue
        nm = b.GetNetInfo().GetNetItem(n).GetNetname()
        sp = simplify(ij)
        for u, v in zip(sp, sp[1:]):
            plan_segs.append(dict(net=nm, layer="F.Cu" if L == "F" else "B.Cu", w=round(w, 4),
                                  a=[round(u[0], 4), round(u[1], 4)], b=[round(v[0], 4), round(v[1], 4)]))
    mm = sum(len(ij) for n, ij in got) * G''')
s+='''
from router.fr_keepout import trunk_fix
key = trunk_fix.board_key(src)
Path("data/trunks").mkdir(exist_ok=True)
json.dump(dict(stats=dict(kept_segments=len(plan_segs), wires_laid=tot, mm=round(totmm, 1), source="E403 pad-clear A*"), segments=plan_segs,
               board_key=key, board=bid), open("data/trunks/%s.json" % key, "w"))
print("plan", bid, key, len(plan_segs))
'''
open(p,'w').write(s)
