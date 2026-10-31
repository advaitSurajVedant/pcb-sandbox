s = open("scripts/e280_labels.py").read()
s = s.replace("runs/builder/e280", "runs/builder/e281")
s = s.replace('        nl = len(raw["layers"])\n', '''        nl = len(raw["layers"])
        bl = []
        for b in found:
            if len(b["ends_a"]) >= 3 and len(b["nets"]) == len(b["ends_a"]):
                w_ = len(b["ends_a"]); e1, e2 = b["ends_a"], b["ends_b"]
                bl.append((b, (sum(p[0] for p in e1) / w_, sum(p[1] for p in e1) / w_), (sum(p[0] for p in e2) / w_, sum(p[1] for p in e2) / w_)))
        def cross(p, q, r, s_):
            d = lambda a, b_, c: (b_[0] - a[0]) * (c[1] - a[1]) - (b_[1] - a[1]) * (c[0] - a[0])
            return d(p, q, r) * d(p, q, s_) < 0 and d(r, s_, p) * d(r, s_, q) < 0
        zl = {}
        for z in bi["zones"]:
            zl.setdefault(z[0], set()).add(z[1])
        bnets = bi["nets"]
''', 1)
s = s.replace("            wb = 3 if w >= 8", '''            nx = sum(1 for (b2, c1, c2) in bl if b2 is not b and cross(ca, cb, c1, c2))
            xs_ = [p[0] for p in ea + eb]; ys_ = [p[1] for p in ea + eb]
            bx0, bx1, by0, by1 = min(xs_) - 1, max(xs_) + 1, min(ys_) - 1, max(ys_) + 1
            area = max(1.0, (bx1 - bx0) * (by1 - by0)); mine = set(bn)
            pc = [0] * 4; pa_ = [0.0] * 4
            for p in bi["pads"]:
                if bx0 <= p[0] <= bx1 and by0 <= p[1] <= by1 and not (p[7] < len(bnets) and bnets[p[7]] in mine):
                    for l in range(min(nl, 4)):
                        if p[6] >> l & 1:
                            pc[l] += 1; pa_[l] += p[2] * p[3]
            zf = [1.0 if l in zl else 0.0 for l in range(min(nl, 4))] + [0.0] * (4 - min(nl, 4))
            ctx = [nx, math.log1p(w), math.log1p(L), math.log1p(area), min(nl, 8)] + \\
                  [math.log1p(c) for c in pc] + [min(1.0, a / area) for a in pa_] + zf
            wb = 3 if w >= 8''', 1)
s = s.replace('"rule": 0,\n                              "f": (min(i', '"rule": 0, "x": ctx + [min(i, w - 1 - i), pitch],\n                              "f": (min(i')
s = s.replace('"rule": 0, "f": (wb, lb, pl, min(nl, 4))', '"rule": 0, "x": ctx + [pl], "f": (wb, lb, pl, min(nl, 4))')
s = s.replace('"rule": 0, "f": (wb, lb, min(nl, 4), 0', '"rule": 0, "x": ctx + [0 if b["order"] == "same" else 1], "f": (wb, lb, min(nl, 4), 0')
s = s.split("if __name__")[0]
s += open("scripts/e281_tail.py").read()
open("scripts/e281_context.py", "w").write(s)
