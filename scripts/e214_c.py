import re
p='router/core/trunk.py'
s=open(p).read()
# 1. no ribbon path -> all lost (C1)
s=s.replace('''    if len(plan_pts) < 2:
        rep["why"] = "path too short"
        return [], [], rep
    P = R.Poly(plan_pts)''','''    if prm.get("c1") and prm.get("astar", 1) and "astar" not in rep and len(plan_pts) >= 2:
        rep["why"] = "no ribbon path"
        rep["lost"] = list(range(n))
        return [], [], rep
    if len(plan_pts) < 2:
        rep["why"] = "path too short"
        return [], [], rep
    P = R.Poly(plan_pts)''',1)
# 2. lost list at finish
s=s.replace('''        rep["vias"] = len(vias)
        rep["len_mm"] = round(rep["trunk_mm"] + rep["ends_mm"], 1)''','''        rep["lost"] = sorted({f[0] for f in rep["fails"] if f[1] in ("trunk", "end")})
        rep["vias"] = len(vias)
        rep["len_mm"] = round(rep["trunk_mm"] + rep["ends_mm"], 1)''',1)
# 3. lay_all
a=s.index('def lay_all')
b=s.index('def main')
new='''def sub_bundle(bd, idx):
    return dict(bd, wires=len(idx), nets=[bd["nets"][i] for i in idx], ends_a=[bd["ends_a"][i] for i in idx],
                ends_b=[bd["ends_b"][i] for i in idx])


def merge(r0, r1, idx, kind):
    """add sub-run r1 (wires idx of the bundle) to bundle report r0"""
    r0["laid"] += r1["laid"]
    r0["vias"] = r0.get("vias", 0) + r1.get("vias", 0)
    r0["len_mm"] = round(r0.get("len_mm", 0.0) + r1.get("len_mm", 0.0), 1)
    r0["trunk_mm"] = round(r0.get("trunk_mm", 0.0) + r1.get("trunk_mm", 0.0), 1)
    r0["ends_mm"] = round(r0.get("ends_mm", 0.0) + r1.get("ends_mm", 0.0), 1)
    r0[kind] = r0.get(kind, 0) + r1["laid"]


def rescue(c, ob, bd, res, accepted, acc, vias_all, grid, prm):
    """E214 C1/C2: wires whose trunk or end failed: C2 first retries them as two half ribbons, then C1 lays each alone (guided)."""
    w0, v0, r0 = res
    lost = [i for i in r0.get("lost", []) if i not in r0.get("gone", [])]
    if not lost or "fallback" in r0:
        return res
    r0["fails"] = [f for f in r0["fails"] if f[0] not in lost or f[1] not in ("trunk", "end")] + \\
        [dict_ for dict_ in ()] if False else r0["fails"]
    w0, v0 = list(w0), list(v0)
    if prm.get("c2") and len(lost) >= 2:
        h = len(lost) // 2
        left = []
        for part in (lost[:h], lost[h:]):
            if len(part) == 1:
                left += part
                continue
            sb = sub_bundle(bd, part)
            w1, v1, r1 = lay_bundle(c, ob, sb, accepted, acc, vias_all, grid, dict(prm, c1=1, c2=0))
            w0 += w1
            v0 += v1
            merge(r0, r1, part, "half")
            left += [part[j] for j in r1.get("lost", range(len(part)))] if "fallback" not in r1 else []
        lost = left
    nl = 0
    for i in lost:
        w1, v1, r1 = G.lay_bundle(c, ob, sub_bundle(bd, [i]), accepted, acc, vias_all, grid, dict(prm, k=prm.get("fk", 0.5)))
        w0 += w1
        v0 += v1
        merge(r0, r1, [i], "single")
        r0["trunk_mm"] -= r1.get("trunk_mm", 0.0)
        r0["ends_mm"] += r1.get("len_mm", 0.0)
        for f in r1["fails"]:
            r0["fails"].append([i, "guided"] + list(f[1:2]))
    r0["rescued"] = r0["laid"]
    return w0, v0, r0


def lay_all(c, ob, bundles, accepted, acc, vias_all, grid, prm):
    """E214 B1: every bundle's trunk first (longest first), then all ends, in the same order. C1/C2: then rescue the lost wires."""
    if not (prm.get("pass2") or prm.get("c1") or prm.get("c2")):
        return None
    def span(bd):
        ea, eb = bd["ends_a"], bd["ends_b"]
        return -math.dist((sum(e[0] for e in ea) / len(ea), sum(e[1] for e in ea) / len(ea)),
                          (sum(e[0] for e in eb) / len(eb), sum(e[1] for e in eb) / len(eb)))
    order = sorted(range(len(bundles)), key=lambda k: span(bundles[k])) if prm.get("pass2") else list(range(len(bundles)))
    out, pend = {}, {}
    p1 = dict(prm, _defer=1) if prm.get("pass2") else prm
    for k in order:
        r = lay_bundle(c, ob, bundles[k], accepted, acc, vias_all, grid, p1)
        if r[0] is DEFER:
            pend[k] = r
        else:
            out[k] = r
    for k in order:
        if k in pend:
            out[k] = pend[k][1]()
    if prm.get("c1") or prm.get("c2"):
        for k in order:
            out[k] = rescue(c, ob, bundles[k], out[k], accepted, acc, vias_all, grid, prm)
    return [out[k] for k in range(len(bundles))]


'''
s=s[:a]+new+s[b:]
s=s.replace('pass2=0.0, far=0.0, d1=0.0)','pass2=0.0, far=0.0, d1=0.0, c1=0.0, c2=0.0)')
s=s.replace('"--pass2", "--far", "--d1")','"--pass2", "--far", "--d1", "--c1", "--c2")')
open(p,'w').write(s)
