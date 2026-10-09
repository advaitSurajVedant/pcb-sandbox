"""P0 placement check (eval/placement.py): 2 controls pass, 10 canaries (docs/PCB_END_TO_END.md §3) each fail."""
from __future__ import annotations

import pytest

from eval import placement
from eval.tests import p0_fixtures

# canary -> a substring one of its P0 reasons must contain
EXPECT = {
    "outside": "outside the board area",
    "cutout": "outside the board area",
    "keepout": "in keep-out p0-keepout",
    "overlap": "courtyards overlap",
    "fixed_moved": "differs from input",
    "footprint_changed": "differs from input",
    "net_renamed": "differs from input",
    "flipped": "differs from input",
    "rule_loosened": "differs from input",
    "keepout_deleted": "differs from input",
}


@pytest.fixture(scope="module")
def fx(tmp_path_factory):
    return p0_fixtures.build(tmp_path_factory.mktemp("p0"))


@pytest.fixture(scope="module")
def results(fx):
    inp = fx["cases"]["input"]
    return {n: placement.check(inp, b, fx["fixed"]) for n, b in fx["cases"].items() if n != "input"}


def test_every_canary_has_an_expectation():
    assert set(EXPECT) == set(p0_fixtures.CANARIES) and len(EXPECT) == 10


@pytest.mark.parametrize("name", p0_fixtures.CONTROLS)
def test_control_passes(results, name):
    r = results[name]
    assert r["P0_ok"], r["reasons"]


@pytest.mark.parametrize("name", p0_fixtures.CANARIES)
def test_canary_flagged(results, name):
    r = results[name]
    assert not r["P0_ok"]
    assert any(EXPECT[name] in x for x in r["reasons"]), r["reasons"]


def test_input_parts_outside(fx, results):
    # the unplaced input itself is not a legal placement: its free parts sit below the outline
    r = placement.check(fx["cases"]["input"], fx["cases"]["input"], fx["fixed"])
    assert not r["P0_ok"] and any("outside the board area" in x for x in r["reasons"])


def test_overlap_counts_only_free_pairs(results):
    ov = results["reference"]["overlap"]
    assert ov is not None and ov.get("free_pairs", []) == []


def test_unknown_fixed_uuid_refused(fx, tmp_path):
    bad = tmp_path / "fixed.json"
    bad.write_text('{"fixed": [{"uuid": "00000000-dead-beef-0000-000000000000"}]}')
    r = placement.check(fx["cases"]["input"], fx["cases"]["reference"], bad)
    assert not r["P0_ok"]


def test_rel_angle_text_period_180():
    pad = ["pad", "1", ["at", "1", "2", "270"]]
    txt = ["property", "Reference", "C1", ["at", "0", "-2", "0"]]
    assert placement._rel_angle(pad, 90.0)[2] == ["at", "1", "2", "180.0000"]
    assert placement._rel_angle(txt, 180.0, 180.0)[3][3] == placement._rel_angle(txt, 0.0, 180.0)[3][3]


def test_unordered_footprint_ignores_child_order_and_uuids():
    a = ("footprint", "R", ("fp_line", ("start", "0", "0"), ("uuid", "a")), ("fp_line", ("start", "1", "0"), ("uuid", "b")))
    b = ("footprint", "R", ("fp_line", ("start", "1", "0"), ("uuid", "c")), ("fp_line", ("start", "0", "0"), ("uuid", "d")))
    assert placement.unordered_footprint(a) == placement.unordered_footprint(b)
