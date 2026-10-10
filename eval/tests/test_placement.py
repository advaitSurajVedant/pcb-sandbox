"""P0 placement check (eval/placement.py): 2 controls pass, 10 canaries (docs/PCB_END_TO_END.md §3) each fail.
Parts without a courtyard (docs/decisions/ADR-0007): 4 more controls pass, 2 more canaries fail."""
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


# ---------------------------------------------------------------- parts without a courtyard (ADR-0007)

PAD_BOX = "no courtyard: pad box"


@pytest.fixture(scope="module")
def nc(fx):
    """P0 results of the no-courtyard family. G1 (no pads, no courtyard) is free only in NC_LOGO_FREE; in the other
    cases it is listed as fixed, so they test the pad box alone."""
    fam = fx["nc"]
    g_fixed = placement.load_fixed(fx["fixed"]) | {p0_fixtures.LOGO_UUID}
    return {n: placement.check(fam["input"], b, fx["fixed"] if n in p0_fixtures.NC_LOGO_FREE else g_fixed)
            for n, b in fam["cases"].items()}


def _box_pairs(r):
    return {(q["a"], q["b"]): q["mm2"] for q in r["geometry"]["box_overlaps"]}


@pytest.mark.parametrize("name", p0_fixtures.NC_CONTROLS)
def test_nocourtyard_control_passes(nc, name):
    assert nc[name]["P0_ok"], nc[name]["reasons"]


@pytest.mark.parametrize("name", p0_fixtures.NC_CANARIES)
def test_nocourtyard_canary_flagged(nc, name):
    r = nc[name]
    assert not r["P0_ok"]
    assert r["reasons"] and all(PAD_BOX in x for x in r["reasons"]), r["reasons"]


def test_nocourtyard_parts_use_the_pad_box(nc):
    parts = {p["ref"]: p for p in nc["nc_control"]["geometry"]["parts"]}
    assert parts["N1"]["extent"] == parts["N2"]["extent"] == "pad box" and not parts["N1"]["courtyard"]
    assert parts["N1"]["outside_mm2"] == 0.0 and parts["N2"]["keepouts"] == []


def test_pad_box_at_45_degrees_clear_in_own_frame_passes(fx, nc):
    # fix A: two parts at 45 degrees side by side, 0.4 mm apart. Their board-frame pad boxes overlap (the fixture
    # says by how much); the oriented boxes do not, so P0 passes.
    assert fx["nc"]["meta"]["nc_pair45_clear"]["board_box_overlap_mm2"] > 1.0
    r = nc["nc_pair45_clear"]
    assert r["P0_ok"], r["reasons"]
    assert r["geometry"]["box_overlaps"] == []


def test_pad_box_at_45_degrees_truly_overlapping_fails(nc):
    # the same pair 0.8 mm apart: the 3.0 x 1.2 mm boxes share 3.0 x 0.4 mm in the parts' own frame
    w, h = p0_fixtures.NC_BOX_MM
    r = nc["nc_pair45_overlap"]
    assert not r["P0_ok"]
    assert _box_pairs(r) == {("N1", "N2"): pytest.approx(w * (h - 0.8), abs=0.01)}


def test_pad_box_overlap_at_0_degrees_fails(nc):
    # the pair path of geometry(): no courtyard on either part, so KiCad DRC is silent and the pad boxes decide
    w, h = p0_fixtures.NC_BOX_MM
    r = nc["nc_pair0_overlap"]
    assert not r["P0_ok"] and r["overlap"]["ok"]
    assert _box_pairs(r) == {("N1", "N2"): pytest.approx((w - 1.0) * (h - 0.4), abs=0.01)}


@pytest.fixture(scope="module")
def ncr(fx):
    """P0 results of the round-pad family (ADR-0007 amendment 1): its own input, N1 and N2 free, no G1."""
    fam = fx["nc"]["round"]
    return {n: placement.check(fam["input"], b, fx["fixed"]) for n, b in fam["cases"].items()}


def test_round_pads_at_45_degrees_neighbour_in_own_frame_corner_fails(fx, ncr):
    # amendment 1: the own-frame pad box stays as written. With round pads at 45 degrees its corners reach past the
    # box merged from the pads in the board frame; a neighbour in such a corner fails although the two board-frame
    # boxes do not touch (the Photodiode_dethead case of the calibration).
    m = fx["nc"]["meta"]["ncr_round45_corner"]
    assert m["board_box_overlap_mm2"] == 0.0 and m["board_box_gap_mm"] == pytest.approx(0.02, abs=0.001)
    assert m["corner_depth_mm"] == pytest.approx(0.187, abs=0.002)
    r = ncr["ncr_round45_corner"]
    assert not r["P0_ok"] and r["parsed"]["ok"] and r["overlap"]["ok"]
    assert len(r["reasons"]) == 1 and PAD_BOX in r["reasons"][0], r["reasons"]
    assert _box_pairs(r) == {("N1", "N2"): pytest.approx(m["corner_depth_mm"] ** 2, abs=0.003)}


def test_round_pads_at_45_degrees_neighbour_clear_of_the_corner_passes(fx, ncr):
    # the same pair with N2 0.05 mm beyond the corner's tip: nothing shared, P0 passes
    m = fx["nc"]["meta"]["ncr_round45_clear"]
    assert m["board_box_overlap_mm2"] == 0.0 and m["corner_depth_mm"] == pytest.approx(-0.053, abs=0.002)
    r = ncr["ncr_round45_clear"]
    assert r["P0_ok"], r["reasons"]
    assert r["geometry"]["box_overlaps"] == []
    parts = {q["ref"]: q for q in r["geometry"]["parts"]}
    assert parts["N1"]["extent"] == "pad box" and parts["N1"]["outside_mm2"] == 0.0


def test_keepout_that_allows_footprints_passes(fx, nc):
    # N1 and N2 stand inside the rule area p0-tracks-only, which forbids tracks but not footprints: not a keep-out
    # for P0. The board's footprint keep-out (p0-keepout) is the only one counted.
    text = fx["nc"]["cases"]["nc_control"].read_text()
    assert "p0-tracks-only" in text and "p0-keepout" in text
    r = nc["nc_control"]
    assert r["P0_ok"], r["reasons"]
    assert r["geometry"]["keepouts"] == 1
    assert all(p["keepouts"] == [] for p in r["geometry"]["parts"])


def test_footprint_without_pads_or_courtyard_over_a_part_passes(nc):
    # fix B: free G1 (silk lines only) lies over another part; it has no extent in P0, and the result names it
    r = nc["nc_logo_over_part"]
    assert r["P0_ok"], r["reasons"]
    assert r["no_extent"] == ["G1"]
    g = [p for p in r["geometry"]["parts"] if p["ref"] == "G1"]
    assert len(g) == 1 and g[0]["extent"] == "none" and g[0]["outside_mm2"] is None
    assert r["geometry"]["no_extent"][0]["free"] is True


def test_footprint_without_pads_or_courtyard_outside_the_outline_passes(nc):
    # fix B, by ADR-0007: with no extent, free G1 below the outline is not "outside the board area"
    r = nc["nc_logo_outside"]
    assert r["P0_ok"], r["reasons"]
    assert r["no_extent"] == ["G1"]


def test_fixed_footprint_without_extent_may_not_move(fx):
    # the parsed comparison still covers a part with no extent: G1 listed as fixed, then moved
    fam = fx["nc"]
    g_fixed = placement.load_fixed(fx["fixed"]) | {p0_fixtures.LOGO_UUID}
    r = placement.check(fam["input"], fam["cases"]["nc_logo_over_part"], g_fixed)
    assert not r["P0_ok"] and any("differs from input" in x for x in r["reasons"]), r["reasons"]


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
