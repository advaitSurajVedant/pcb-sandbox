from router.fr_keepout import trunk_cut


def test_cut_plan_drops_most_crossed(monkeypatch):
    plan = {"segments": [
        {"net": "A", "layer": "F.Cu", "a": [0, 0], "b": [10, 0], "w": 0.2},
        {"net": "B", "layer": "F.Cu", "a": [0, 5], "b": [10, 5], "w": 0.2}]}
    pads = {"A": [(0, 0), (10, 0)], "B": [(0, 5), (10, 5)], "C": [(5, -1), (5, 6)]}
    monkeypatch.setattr(trunk_cut, "pads_by_net", lambda p: pads)
    runs, order = trunk_cut.rank(plan, "x")
    assert [r["cross"] for r in runs] == [1, 1]
    new, drop = trunk_cut.cut_plan(plan, "x", 0.5)
    assert len(drop) == 1 and len(new["segments"]) == 1
    assert trunk_cut.cut_plan(plan, "x", 0)[0]["segments"] == plan["segments"]
