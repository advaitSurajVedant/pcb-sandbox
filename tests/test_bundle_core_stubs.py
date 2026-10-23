from router.bundle_core import model, stubs


def _d(pads=()):
    return {"width": 0.2, "clearance": 0.2, "netcls": {}, "obstacles": list(pads), "keepouts": [], "edges": [],
            "bbox": (0, 0, 20, 20)}


def test_stub_goes_around_a_foreign_pad():
    d = _d([((4.5, 4.0, 5.5, 6.0), None)])  # foreign pad between P and Q
    ck = model.Checker(d)
    ix = stubs.Index(ck)
    P, Q = (3.0, 5.0), (7.0, 5.0)
    poly = stubs.stub(ck, ix, "F.Cu", "A", P, Q, (P, Q))
    assert poly and poly[0] == P and poly[-1] == Q
    assert ck.violations(poly, "F.Cu", "A", exempt=(P, Q)) == 0


def test_route2_uses_a_via_when_a_wall_blocks_one_layer():
    wall = ((6.0, 1.0, 6.4, 19.0), ["F.Cu"])  # F.Cu wall near Q: the end must be on B.Cu
    wall2 = ((4.0, 1.0, 4.4, 19.0), ["B.Cu"])  # B.Cu wall near P: the start must be on F.Cu
    ck = model.Checker(_d([wall, wall2, ((2.8, 4.8, 3.2, 5.2), None), ((6.8, 4.8, 7.2, 5.2), None)]))
    ix = stubs.Index(ck)
    P, Q = (3.0, 5.0), (7.0, 5.0)
    res = stubs.route2(ck, ix, "A", P, Q, (0.6, 0.3))
    assert res is not None
    runs, vias = res
    assert vias and {ly for ly, _ in runs} == {"F.Cu", "B.Cu"}


def test_exempt_only_the_centre_of_the_end_pad():
    big = (0.0, 0.0, 2.0, 0.6)
    assert model.exempt_hit(big, [(1.0, 0.3)])
    assert not model.exempt_hit(big, [(1.0, 0.9)])
