from router.bundle_core import yielding as y

LANES = [
    {"net": "A", "poly": [(0, 5), (10, 5)], "width": 0.2, "layer": "F.Cu"},
    {"net": "B", "poly": [(0, 20), (10, 20)], "width": 0.2, "layer": "F.Cu"},
    {"net": "A", "poly": [(0, 6), (10, 6)], "width": 0.2, "layer": "B.Cu"},
]
VIAS = [(5, 5.2, "C"), (50, 50, "D")]


def test_seg_dist():
    assert y._seg_dist((0, 0), (10, 0), (5, -1), (5, 1)) == 0.0
    assert abs(y._seg_dist((0, 0), (10, 0), (0, 2), (10, 2)) - 2.0) < 1e-9


def test_blocking_and_pick():
    opens = [((5, 0), (5, 10))]
    hit = y.blocking_nets(opens, LANES, VIAS)
    assert hit == {"A": 2, "C": 1}
    assert y.pick(hit, LANES, made=40) == ["A", "C"]      # cap 4 lanes
    assert y.pick(hit, LANES, made=10) == ["A"] or y.pick(hit, LANES, made=10) == ["C"]  # cap 1 lane: A has 2 lanes, so C
    assert y.pick(hit, LANES, made=10) == ["C"]


def test_inert_without_opens():
    assert y.blocking_nets([], LANES, VIAS) == {}
    assert y.open_pairs({"unconnected_items": []}) == []
    r = {"unconnected_items": [{"items": [{"pos": {"x": 1, "y": 2}}, {"pos": {"x": 3, "y": 4}}]}]}
    assert y.open_pairs(r) == [((1, 2), (3, 4))]
