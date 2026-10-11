import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from pool_v2_cands import classify, kept, rules, split  # noqa: E402

FP = {"a1": "FA", "a2": "FA", "b1": "FB", "c1": "FC", "c2": "FC", "e1": None}
FIXED = {"FA", "FB"}  # FC is free


def it(u):
    return {"uuid": u, "description": ""}


def test_split_four_items():
    v = [
        {"type": "clearance", "items": [it("a1"), it("b1")]},       # fixed against fixed
        {"type": "silk", "items": [it("c1"), it("c2")]},            # one footprint, no board item
        {"type": "overlap", "items": [it("c1"), it("a1")]},         # free against fixed: placement
        {"type": "copper_edge_clearance", "items": [it("c1"), it("e1")]},  # free against a board item
    ]
    s = split(v, FP, FIXED, set())
    assert s["intrinsic_items"] == 2 and s["placement_items"] == 2
    assert s["placement_types"] == {"overlap": 1, "copper_edge_clearance": 1}
    assert s["unmapped"] == 0
    assert classify([it("a1"), it("e1")], None, FIXED, FP)[0] == "intrinsic"  # fixed vs board item
    assert classify([it("zz")], None, FIXED, FP) == ("intrinsic", ["zz"])   # unmapped: no part name, board item


def row(b, cls="INPUT ITEMS", **kw):
    r = {"board": b, "class": cls, "outline_closed": True, "free_parts": 5, "has_split": True,
         "intrinsic_items": 0, "legal_known": True, "repository": b, "footprints": 10, "repo_in_place_v1": False}
    r.update(kw)
    return r


def test_rules_and_kept():
    assert rules(row("x", "CAN BE CLEAN")) == (True, True)
    assert rules(row("x", outline_closed=False))[1] is False
    assert rules(row("x", free_parts=2))[1] is False
    assert rules(row("x", intrinsic_items=3))[1] is False
    assert rules(row("x", legal_known=False))[1] is False
    assert rules(row("x", has_split=False))[1] is False
    rs = [row("p", repository="r", footprints=5, rule_B=True), row("q", repository="r", footprints=9, rule_B=True),
          row("s", repository="t", repo_in_place_v1=True, rule_B=True), row("u", repository="v", rule_B=False)]
    assert kept(rs, "rule_B") == [False, True, False, False]
