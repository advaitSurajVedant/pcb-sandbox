"""KeptLayer.near + bbox exits give the same answers as linear scans (pcb-bcvs step 11)."""
import random

from router.bundle_core import model, stubs
from router.fr_keepout import lanes as L


def _d():
    obst = []
    rnd = random.Random(1)
    for _ in range(25):
        x, y = rnd.uniform(3, 37), rnd.uniform(3, 17)
        obst.append(((x - 0.3, y - 0.3, x + 0.3, y + 0.3), rnd.choice([["F.Cu"], ["B.Cu"], ["F.Cu", "B.Cu"]])))
    return {"conns": [], "bbox": (0.0, 0.0, 40.0, 20.0), "width": 0.2, "clearance": 0.2, "netcls": {},
            "obstacles": obst, "segments": [], "edges": [], "keepouts": []}


class _Lin:
    """Drop-in for ck.kept that scans every wire of the layer."""

    def __init__(self, kept):
        self.k = kept

    def near(self, layer, *a):
        return list(self.k.get(layer, ()))


def _violations_linear(self, poly, layer, net, exempt=()):
    n = 0
    x0, y0, x1, y1 = self.bbox
    r = self.w / 2 + self.c
    for p in poly:
        if not (x0 + self.gap <= p[0] <= x1 - self.gap and y0 + self.gap <= p[1] <= y1 - self.gap):
            n += 1
    for a, b in zip(poly, poly[1:]):
        for rect, ly in self.pads:
            if ly and layer not in ly:
                continue
            if model.exempt_hit(rect, exempt):
                continue
            if L.seg_rect(a, b, rect) < r:
                n += 1
        for rect, ly in self.keep:
            if layer in ly and L.seg_rect(a, b, rect) < self.w / 2:
                n += 1
        for e in self.edges:
            if L.seg_seg(a, b, (e[0], e[1]), (e[2], e[3])) < self.gap:
                n += 1
        M = self.w + self.c
        for c, e, onet in self.kept.k.get(layer, ()):
            need = M if onet != net else self.w
            if L.seg_seg(a, b, c, e) < need - 1e-6:
                n += 1
    return n


def _seg_vs_vias_linear(ck, a, b, net, via):
    d = via[0] / 2 + ck.w / 2 + ck.c - 1e-6
    for v, onet in getattr(ck, "vias", ()):
        if onet != net and L.seg_seg(a, b, v, v) < d:
            return False
    return True


def _fill(ck, rnd, n, reset_at):
    for i in range(n):
        if i == reset_at:
            ck.kept = model.KeptDict()
        x, y = rnd.uniform(2, 38), rnd.uniform(2, 18)
        poly = [(x, y), (x + rnd.uniform(-4, 4), y + rnd.uniform(-3, 3))]
        ck.keep_lane(poly, rnd.choice(["F.Cu", "B.Cu"]), "N" + str(rnd.randrange(6)))


def test_near_matches_linear():
    rnd = random.Random(7)
    ck = model.Checker(_d())
    ck.vias = [((rnd.uniform(2, 38), rnd.uniform(2, 18)), "N" + str(rnd.randrange(6))) for _ in range(15)]
    _fill(ck, rnd, 40, 15)
    assert sum(len(v) for v in ck.kept.values()) > 0
    ix = stubs.Index(ck)
    via = (0.6, 0.3)
    saved = ck.kept
    for _ in range(300):
        ly, net = rnd.choice(["F.Cu", "B.Cu"]), "N" + str(rnd.randrange(6))
        p = (rnd.uniform(1, 39), rnd.uniform(1, 19))
        q = (p[0] + rnd.uniform(-3, 3), p[1] + rnd.uniform(-3, 3))
        poly = [p, q, (q[0] + rnd.uniform(-2, 2), q[1] + rnd.uniform(-2, 2))]
        ck.kept = saved
        fast = (ck.violations(poly, ly, net), stubs._pt_ok(ck, ix, p, ly, net, ()), stubs._via_ok(ck, ix, p, net, via),
                stubs._seg_vs_vias(ck, p, q, net, via))
        ck.kept = _Lin(saved)
        slow = (_violations_linear(ck, poly, ly, net), stubs._pt_ok(ck, ix, p, ly, net, ()),
                stubs._via_ok(ck, ix, p, net, via), _seg_vs_vias_linear(ck, p, q, net, via))
        ck.kept = saved
        assert fast == slow
