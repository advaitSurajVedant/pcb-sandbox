import re
p = "router/core/trunk.py"
L = open(p).read().split("\n")
# lines are 1-based: ends block 289..342 (index 288..341)
i0 = next(i for i, l in enumerate(L) if l.startswith("    # ---- ends, outer slots first"))
i1 = next(i for i, l in enumerate(L) if l.startswith("    return wires, vias, rep") and i > i0)
blk = L[i0:i1 + 1]
new = ["    def finish():"] + [("    " + l if l.strip() else l) for l in blk]
new += ["", "    if prm.get(\"_defer\") is not None:", "        return DEFER, finish, rep", "    return finish()"]
L[i0:i1 + 1] = new
s = "\n".join(L)
s = s.replace('da = prm.get("d", 0) or 2 * (bd.get("pitch_a") or 1.27)', 'fct = prm.get("_f", 2)\n    da = prm.get("d", 0) or fct * (bd.get("pitch_a") or 1.27)')
s = s.replace('db = prm.get("d", 0) or 2 * (bd.get("pitch_b") or 1.27)', 'db = prm.get("d", 0) or fct * (bd.get("pitch_b") or 1.27)')
s = s.replace('''    if sb - sa < 1.0 + 2 * taper * len(inside):
        rep2 = None''', '''    if sb - sa < 1.0 + 2 * taper * len(inside):
        if prm.get("d1") and fct > 1:   # E214 B3: retry a short bundle with the trunk starting 1 pitch from the pins
            return lay_bundle(c, ob, bd, accepted, acc, vias_all, grid, dict(prm, _f=1))
        rep2 = None''')
s = s.replace('def main():', '''DEFER = object()


def lay_all(c, ob, bundles, accepted, acc, vias_all, grid, prm):
    """E214 B1: every bundle's trunk first (longest first), then all ends, in the same order."""
    if not prm.get("pass2"):
        return None
    def span(bd):
        ea, eb = bd["ends_a"], bd["ends_b"]
        return -math.dist((sum(e[0] for e in ea) / len(ea), sum(e[1] for e in ea) / len(ea)),
                          (sum(e[0] for e in eb) / len(eb), sum(e[1] for e in eb) / len(eb)))
    order = sorted(range(len(bundles)), key=lambda k: span(bundles[k]))
    out, pend = {}, {}
    p1 = dict(prm, _defer=1)
    for k in order:
        r = lay_bundle(c, ob, bundles[k], accepted, acc, vias_all, grid, p1)
        if r[0] is DEFER:
            pend[k] = r
        else:
            out[k] = r
    for k in order:
        if k in pend:
            out[k] = pend[k][1]()
    return [out[k] for k in range(len(bundles))]


def main():''')
s = s.replace('prm = dict(b=0.3, v=5.0, k=0.0, d=0.0, inner=0.0, shift=0.4, arm=0.0)', 'prm = dict(b=0.3, v=5.0, k=0.0, d=0.0, inner=0.0, shift=0.4, arm=0.0, pass2=0.0, far=0.0, d1=0.0)')
s = s.replace('"--shift", "--arm")', '"--shift", "--arm", "--pass2", "--far", "--d1")')
s = s.replace('layfn=lay_bundle)))', 'layfn=lay_bundle, layall=lay_all)))')
s = s.replace('    import json\n    print(json.dumps(G.run', '    import json\n    RP.FAR = int(prm["far"])\n    print(json.dumps(G.run')
open(p, "w").write(s)
g = "router/core/guided.py"
t = open(g).read()
t = t.replace("def run(src, planf, dst, repf, lock=False, prm=None, layfn=None):", "def run(src, planf, dst, repf, lock=False, prm=None, layfn=None, layall=None):")
t = t.replace('''    for bd in plan["bundles"]:
        t1 = time.time()
        w, v, r = (layfn or lay_bundle)(c, ob, bd, accepted, acc, vias_all, plan["grid"], prm)
        r["s"] = round(time.time() - t1, 1)
        allw += w
        allv += v
        reps.append(r)''', '''    res = layall(c, ob, plan["bundles"], accepted, acc, vias_all, plan["grid"], prm) if layall else None
    for k, bd in enumerate(plan["bundles"]):
        t1 = time.time()
        w, v, r = res[k] if res else (layfn or lay_bundle)(c, ob, bd, accepted, acc, vias_all, plan["grid"], prm)
        r["s"] = round(time.time() - t1, 1)
        allw += w
        allv += v
        reps.append(r)''')
open(g, "w").write(t)
r = "router/core/ribpath.py"
t = open(r).read()
t = t.replace("DEBUG = False\n", "DEBUG = False\nFAR = 0   # E214 B2: pin-row exits hemmed in by pads: keep looking outward for a free start instead of giving up\n")
t = t.replace("                if sk > 0.05:   # two-row", "                if sk > 0.05 or FAR:   # two-row")
t = t.replace("        r1 = max(r1, t + (4.0 if sk > 0.05 else 0.5))", "        r1 = max(r1, t + (4.0 if sk > 0.05 else (8.0 if FAR else 0.5)))")
open(r, "w").write(t)
