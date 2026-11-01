from router.fr_keepout import lane_rollback as lr


def _lane(net):
    return {"net": net}


def test_joined_and_unjoined():
    lanes = [_lane("A"), _lane("B")]
    tr = {"A": [((0, 0), (5, 0), "F.Cu", 0.2), ((5, 0), (10, 0), "F.Cu", 0.2)],
          "B": [((0, 2), (4, 2), "F.Cu", 0.2), ((6, 2), (10, 2), "F.Cu", 0.2)]}  # gap: not joined
    pads = [((0, 0, 0.3), (10, 0, 0.3)), ((0, 2, 0.3), (10, 2, 0.3))]
    r = lr.plan(lanes, tr, {}, pads)
    assert r["joined"] == [0] and r["rolled"] == [1] and r["nets"] == ["B"]


def test_via_joins_layers():
    tr = {"A": [((0, 0), (5, 0), "F.Cu", 0.2), ((5, 0), (10, 0), "B.Cu", 0.2)]}
    pads = [((0, 0, 0.3), (10, 0, 0.3))]
    assert lr.plan([_lane("A")], tr, {"A": [(5, 0)]}, pads)["rolled"] == []
    assert lr.plan([_lane("A")], tr, {}, pads)["rolled"] == [0]
