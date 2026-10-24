import sys
sys.path.insert(0, ".")
from router.bundle_core import core, draw, stubs, model
from router.plan import follow

core.TRAFFIC_PLAN = True
core.TRAFFIC_PLAN_S = 20
p = "runs/builder/e074/dry4/LED_port-status/input.kicad_pcb"
orig = follow.lay_rest
cap = {}


def wrap(d, lanes, st, cap_s=60.0):
    cap["d"], cap["lanes"] = d, list(lanes)
    return orig(d, lanes, st, cap_s)


follow.lay_rest = wrap
core.plan(p, None, 100)
d = cap["d"]
ck = model.Checker(d)
ix = stubs.Index(ck)
print("w,c", ck.w, ck.c, "bbox", ck.bbox, "via", d.get("via"))
made = set(l["conn"] for l in cap["lanes"])
n = ok_free = 0
for c in d["conns"]:
    if c["id"] in made:
        continue
    n += 1
    ok_free += bool(draw._probe(ck, ix, c, d.get("via"), half=True))
print("unmade", n, "routable alone, empty board, unconfined", ok_free)
import time
for div in (2, 4):
    t0 = time.monotonic()
    k = 0
    todo = [c for c in d["conns"] if c["id"] not in made][:30]
    for c in todo:
        for ly in ("F.Cu", "B.Cu"):
            if draw.L._pad_on_layer(ck, c["a"], ly) and draw.L._pad_on_layer(ck, c["b"], ly):
                if stubs.stub(ck, ix, ly, c["net"], c["a"], c["b"], (c["a"], c["b"]), step=(ck.w + ck.c) / div, max_exp=30000):
                    k += 1
                    break
    print("div", div, "stub ok", k, "of", len(todo), round(time.monotonic() - t0, 1), "s")
from router.bundle_core.stubs import _pt_ok
import math
blocked = 0
for c in todo:
    P = c["a"]
    ex = (c["a"], c["b"])
    okn = sum(_pt_ok(ck, ix, (P[0] + dx * 0.15, P[1] + dy * 0.15), "F.Cu", c["net"], ex) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy)
    blocked += okn == 0
print("start pads with no free neighbour point at 0.15 mm (F.Cu):", blocked, "of", len(todo))
