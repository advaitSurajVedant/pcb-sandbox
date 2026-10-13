import importlib.util
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("p4c", Path(__file__).resolve().parent.parent / "scripts" / "preview_4c_place_v2.py")
p4c = importlib.util.module_from_spec(spec)
sys.modules["p4c"] = p4c
spec.loader.exec_module(p4c)


def pro():
    cls = {"name": "Default", "track_width": 0.25, "clearance": 0.2, "via_diameter": 0.8}
    return {"net_settings": {"classes": [cls], "netclass_patterns": [{"netclass": "Default", "pattern": "A"}]},
            "board": {"design_settings": {"rules": {"min_track_width": 0.2}}}}


def test_edit_project_up_down_equal():
    src = pro()
    out = p4c.edit_project(src, {"A": 0.5, "B": 0.2, "C": 0.25})
    ns = out["net_settings"]
    w = {c["name"]: c["track_width"] for c in ns["classes"]}
    assert w == {"Default": 0.25, "Default_w500": 0.5, "Default_w200": 0.2}
    assert [c["name"] for c in ns["classes"]][0] == "Default"
    where = {q["pattern"]: q["netclass"] for q in ns["netclass_patterns"]}
    assert where == {"A": "Default_w500", "B": "Default_w200"}  # C equal: stays, no class, no pattern
    for c in ns["classes"]:  # nothing else changes
        assert c["clearance"] == 0.2 and c["via_diameter"] == 0.8
    assert src == pro()  # input not mutated


def test_net_class_wildcard_and_default():
    ns = {"netclass_patterns": [{"netclass": "P", "pattern": "PWR*"}, {"netclass": "Q", "pattern": "X"}]}
    assert p4c.net_class(ns, "PWR1") == "P" and p4c.net_class(ns, "X") == "Q" and p4c.net_class(ns, "Z") == "Default"


def test_thin_after_and_word():
    thin, multi = p4c.thin_after({"A": [0.5], "B": [0.2, 0.25], "C": [0.2]}, {"A": 0.5, "B": 0.25, "C": 0.2})
    assert thin == ["B"] and multi == ["B"]
    assert p4c.place_word(-0.02, False) == "DOWN" and p4c.place_word(0.02, False) == "UP"
    assert p4c.place_word(0.001, False) == "FLAT" and p4c.place_word(0.007, False) == "BETWEEN"
    assert p4c.place_word(0.5, True) == "ILLEGAL"
