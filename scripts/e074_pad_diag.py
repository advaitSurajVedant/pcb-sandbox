import sys
sys.path.insert(0, ".")
from router.bundle_core import core, draw, stubs, model
from router.plan import follow
import math
core.TRAFFIC_PLAN = True
core.TRAFFIC_PLAN_S = 10
p = "runs/builder/e074/dry4/LED_port-status/input.kicad_pcb"
orig = follow.lay_rest
cap = {}
def wrap(d, lanes, st, cap_s=60.0):
    cap["d"] = d
    return orig(d, lanes, st, cap_s)
follow.lay_rest = wrap
core.plan(p, None, 100)
d = cap["d"]
ck = model.Checker(d); ix = stubs.Index(ck)
from collections import Counter
why = Counter()
for c in d["conns"][:40]:
    P = c["a"]; net = c["net"]; ex = (c["a"], c["b"])
    for ly in ("F.Cu",):
        q = P
        for dx, dy in ((0.15,0),(-.15,0),(0,.15),(0,-.15)):
            q = (P[0]+dx, P[1]+dy)
            r = ck.w/2+ck.c
            culprit = None
            for i in ix.near(q):
                rect, l = ck.pads[i]
                if l and ly not in l: continue
                if model.exempt_hit(rect, ex): continue
                if stubs.pt_rect(q, rect) < r:
                    culprit = ("pad", round(stubs.pt_rect(q, rect),2), round(rect[2]-rect[0],2), round(rect[3]-rect[1],2)); break
            why[culprit[0] if culprit else "free"] += 1
            if culprit and why["pad"] < 6: print(culprit, P)
print(dict(why))
print("---- with part clearances")
ck.padc = follow.part_clearance(d, ck, p); ck.padnet = d["obst_net"]
print("loosened pads", len(ck.padc), "of", len(ck.pads))
ix = stubs.Index(ck)
t = Counter()
for c in d["conns"]:
    r = draw._probe(ck, ix, c, d.get("via"), half=True)
    ends = []
    for P in (c["a"], c["b"]):
        n = sum(stubs._pt_ok(ck, ix, (P[0]+dx*s, P[1]+dy*s), ly, c["net"], (c["a"], c["b"])) for dx in (-1,0,1) for dy in (-1,0,1) if dx or dy for s in (.15,.3,.6) for ly in ("F.Cu","B.Cu"))
        ends.append(n > 0)
    t[(bool(r), ends[0], ends[1])] += 1
print(dict(t))
print("---- why the 76")
t = Counter(); n = 0
for c in d["conns"]:
    if draw._probe(ck, ix, c, d.get("via"), half=True): continue
    n += 1
    same = [ly for ly in ("F.Cu","B.Cu") if draw.L._pad_on_layer(ck, c["a"], ly) and draw.L._pad_on_layer(ck, c["b"], ly)]
    res = {}
    for div in (1, 2, 4):
        ok = any(stubs.stub(ck, ix, ly, c["net"], c["a"], c["b"], (c["a"], c["b"]), step=(ck.w+ck.c)/div, max_exp=40000) for ly in same)
        res[div] = ok
    t[(tuple(same), res[1], res[2], res[4], round(math.dist(c["a"], c["b"])) // 5 * 5)] += 1
for k, v in sorted(t.items(), key=lambda kv: -kv[1])[:8]: print(k, v)
print("---- one case")
k = 0
for c in d["conns"]:
    if draw._probe(ck, ix, c, d.get("via"), half=True): continue
    P, Q = c["a"], c["b"]
    print(c["net"], P, Q, "dist", round(math.dist(P, Q), 2), "viol straight", ck.violations([P, Q], "F.Cu", c["net"], exempt=(P, Q)))
    for lab, X in (("P", P), ("Q", Q)):
        free = [(dx, dy) for dx in (-1,0,1) for dy in (-1,0,1) if (dx or dy) and stubs._pt_ok(ck, ix, (X[0]+dx*.3, X[1]+dy*.3), "F.Cu", c["net"], (P, Q))]
        print(lab, "free dirs at .3:", free)
    k += 1
    if k == 3: break
