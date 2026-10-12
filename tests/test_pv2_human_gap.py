import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import pv2_human_gap as m


def test_share():
    assert m.share([], {"A"}, {}) is None
    assert m.share(["n1", "n2"], {"A"}, {"n1": ["A", "B"], "n2": ["C"]}) == 0.5


def test_class_boundaries():
    assert m.board_class(True, 3, 0, 0.9, 0.0) == "LEGAL-ROOM"        # passes P0
    assert m.board_class(False, 3, 2, 0.49, 0.0) == "LEGAL-ROOM"      # g < .5
    assert m.board_class(False, 3, 2, 0.5, 0.3) == "ILLEGAL-ROOM"     # g = .5, g-c = .2
    assert m.board_class(False, 3, 2, 0.5, 0.31) == "UNREAD"          # g-c < .2
    assert m.board_class(False, 3, 2, 0.5, 0.0) == "ILLEGAL-ROOM"
    assert m.board_class(False, 0, 2, None, None) == "UNREAD"         # G empty
    assert m.board_class(False, 3, 0, 0.0, 0.0) == "UNREAD"          # no part named
    assert m.board_class(False, 3, 2, 0.6, None) == "UNREAD"          # no control


def _r(cls, w, four=False):
    return {"board": "b", "cls": cls, "left_worth": w, "four": four}


def test_word_boundaries():
    assert m.word([_r("LEGAL-ROOM", 0.010)]) == "REACHABLE"
    assert m.word([_r("LEGAL-ROOM", 0.009)]) == "NOT-REACHABLE"
    assert m.word([_r("LEGAL-ROOM", 0.0, True), _r("LEGAL-ROOM", 0.0, True)]) == "REACHABLE"
    assert m.word([_r("LEGAL-ROOM", 0.0, True), _r("ILLEGAL-ROOM", 0.0, True)]) == "NOT-REACHABLE"
    assert m.word([_r("LEGAL-ROOM", 0.0, True), _r("UNREAD", 0.0, True)]) == "UNSETTLED"
    assert m.word([_r("LEGAL-ROOM", 0.005), _r("UNREAD", 0.005)]) == "UNSETTLED"  # L+U = .010
    assert m.word([_r("ILLEGAL-ROOM", 0.5)]) == "NOT-REACHABLE"


def test_gap_sets_and_nets():
    g, c = m.gap_sets({"a", "b"}, {"b"}, {"a": ["P", "Q"], "b": ["P", "Q"], "c": ["P", "Q"], "d": ["P"]})
    assert g == ["a"] and c == ["c"]
    assert m.item_net("PTH pad 3 [Net-(R1-Pad1)] of P2") == "Net-(R1-Pad1)"


def test_violation_parts():
    p0 = {"geometry": {"parts": [{"uuid": "u1", "ref": "R1", "outside_mm2": 0.5, "keepouts": []},
                                 {"uuid": "u2", "ref": "R2", "outside_mm2": 0.0, "keepouts": [{"mm2": 2.0}]}],
                       "box_overlaps": []},
          "overlap": {"hits": [{"uuids": ["u1", "fixed"]}, {"uuids": ["u3", "u4"]}]}}
    v = m.violation_parts(p0, {"u1": "R1", "u2": "R2", "u3": "R3"})
    assert v["R1"]["types"] == {"outside_area", "overlap"} and v["R2"]["types"] == {"keepout"}
    assert set(v) == {"R1", "R2", "R3"}
