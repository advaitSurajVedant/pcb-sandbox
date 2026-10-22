from router.fr_keepout import bundles
from router.learn.predict_groups import predict_groups

CONNS = [{"id": "A#0", "net": "A", "a": [0, 0], "b": [10, 0]}, {"id": "B#0", "net": "B", "a": [0, 1], "b": [10, 1]},
         {"id": "C#0", "net": "C", "a": [0, 2], "b": [10, 2]}]


def test_same_part_groups_only_nets_sharing_a_part():
    g = predict_groups(CONNS, 0.4, net_parts={"A": {"U1"}, "B": {"U1", "U2"}, "C": {"U3"}})
    assert [x["nets"] for x in g] == [["A", "B"]]
    assert predict_groups(CONNS, 0.4, net_parts={"A": {"U1"}, "B": {"U2"}, "C": {"U3"}}) == []


def test_designer_groups_follow_label_bundles(tmp_path):
    import json
    lab = tmp_path / "l.json"
    lab.write_text(json.dumps({"bundles": [{"nets": ["A", "B"], "stretch_mm": 5.0}, {"nets": ["C"], "stretch_mm": 9.0}]}))
    g = bundles.designer_groups(CONNS, str(lab))
    assert [x["nets"] for x in g] == [["A", "B"]]
    assert g[0]["conns"] == ["A#0", "B#0"]


def test_default_path_unchanged():
    assert bundles.GROUP_SOURCE is None
    assert predict_groups(CONNS, 0.4) == predict_groups(CONNS, 0.4, net_parts=None)
