"""P0 placement check (eval/placement.py): 2 controls pass, 10 canaries (docs/PCB_END_TO_END.md §3) each fail."""
from __future__ import annotations

import pytest

from eval import integrity, placement, sexpr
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


def test_reference_has_no_free_overlap(results):
    ov = results["reference"]["overlap"]
    assert ov["ok"] and ov["free_pairs"] == 0 and ov["hits"] == [] and not ov["capped"]


def test_overlap_counts_only_free_pairs(monkeypatch):
    # KiCad reports every courtyard pair; P0 counts only pairs with at least one free part (fixed-fixed is the input's)
    def item(u):
        return {"uuid": u, "description": f"Footprint {u}"}
    viol = [{"type": "courtyards_overlap", "items": [item("fx1"), item("fx2")]},
            {"type": "courtyards_overlap", "items": [item("fr1"), item("fx1")]},
            {"type": "clearance", "items": [item("fr1"), item("fr2")]}]
    monkeypatch.setattr(placement.drc, "run", lambda *a, **k: {"report": {"violations": viol}, "kicad_version": "t"})
    ov = placement.overlap("unused.kicad_pcb", {"fr1", "fr2"})
    assert (ov["courtyards_overlap"], ov["free_pairs"], ov["ok"]) == (2, 1, False)
    assert ov["hits"][0]["uuids"] == ["fr1", "fx1"] and len(ov["problems"]) == 1
    assert placement.overlap("unused.kicad_pcb", {"fr2"})["ok"]


def test_overlap_capped_report_fails_closed(monkeypatch):
    # a report at kicad-cli's per-type cap may hide free pairs, so P0 fails even if every listed pair is fixed-fixed
    viol = [{"type": "courtyards_overlap", "items": [{"uuid": "fx1"}, {"uuid": "fx2"}]}] * placement.DRC_CAP
    monkeypatch.setattr(placement.drc, "run", lambda *a, **k: {"report": {"violations": viol}})
    ov = placement.overlap("unused.kicad_pcb", {"fr1"})
    assert ov["capped"] and ov["free_pairs"] == 0 and not ov["ok"]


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


def _canon_fp(own_uuid: str, *lines: str):
    # canonical tuples as compare_parsed builds them (sexpr.parse, then integrity.canon)
    text = f'(footprint "R" (layer "F.Cu") (uuid "{own_uuid}") ' + " ".join(lines) + ")"
    return placement.unordered_footprint(integrity.canon(sexpr.parse(text), {}))


def test_unordered_footprint_ignores_child_order_and_uuids():
    l1 = '(fp_line (start 0 0) (end 1 0) (layer "F.CrtYd") (uuid "{}"))'
    l2 = '(fp_line (start 1 0) (end 1 1) (layer "F.CrtYd") (uuid "{}"))'
    a = _canon_fp("f1", l1.format("a"), l2.format("b"))
    assert a == _canon_fp("f1", l2.format("c"), l1.format("d"))  # child order and child uuids do not count
    assert a != _canon_fp("f2", l1.format("a"), l2.format("b"))  # the footprint's own uuid does
    assert a != _canon_fp("f1", l1.format("a"), l2.replace("(end 1 1)", "(end 1 2)").format("b"))  # geometry does
