from router.fr_keepout import lane_rollback as lr


def test_escalate_takes_whole_bus_and_crossing_nets():
    lanes = [{"net": n, "group": g} for n, g in [("A", 0), ("B", 0), ("C", 0), ("D", 1)]]
    pads = [((0, y, .3), (10, y, .3)) for y in (0, 1, 2, 5)]
    tr = {"X": [((5, -1), (5, 3), "F.Cu", 0.2)],      # crosses the corridors of A..C
          "Y": [((5, 9), (8, 9), "F.Cu", 0.2)],       # far away
          "D": [((0, 5), (10, 5), "F.Cu", 0.2)]}
    res = {"joined": [0, 2, 3], "rolled": [1], "nets": ["B"]}
    r = lr.escalate(lanes, res, pads, tr)
    assert r["rolled"] == [0, 1, 2] and r["nets"] == ["A", "B", "C", "X"] and r["crossing"] == ["X"] and r["open_n"] == 1
    assert "D" not in r["nets"] and "Y" not in r["nets"]


def test_no_open_lane_takes_nothing():
    lanes = [{"net": "A", "group": 0}]
    r = lr.escalate(lanes, {"joined": [0], "rolled": [], "nets": []}, [((0, 0, .3), (10, 0, .3))], {})
    assert r["rolled"] == [] and r["nets"] == [] and r["open_n"] == 0
