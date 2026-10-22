"""eval/structure.py (e11; pcb-nc4l): the five structure numbers on made-up geometry (c = 0.2 mm, w = 0.2 mm), the
keyed record, the row block, and the frozen records of the rs2 suites. Ported from scoreboard/tests/
test_structure_score.py (the tool's tests); the beside-file record test is replaced by the keyed record's."""
import hashlib
import json
import math
from pathlib import Path

import pytest
from shapely.geometry import box

from eval import rulesets, sexpr
from eval import structure as ss

MAIN = Path(__file__).resolve().parents[2]

C = W = 0.2
AREA = box(0, 0, 20, 10)


def wire(x1, y1, x2, y2, net="A", layer="F.Cu", w=0.2):
    return (x1, y1, x2, y2, w, layer, net)


def spaces(*wires, vias=(), pads=(), layers=("F.Cu",)):
    return ss.open_spaces(AREA, list(layers), list(wires), list(vias), list(pads), C, W)


# ---------------------------------------------------------------- open spaces


def test_empty_layer_is_one_space():
    assert spaces()["total"] == 1


def test_plan_example_side_by_side_leaves_two():
    # gap 0.2 = c: the grown wires touch, nothing between them
    assert spaces(wire(0, 5, 20, 5), wire(0, 5.4, 20, 5.4, net="B"))["total"] == 2


def test_plan_example_usable_gap_leaves_three():
    # gap 1.0 >= w + 2c = 0.6: a wire still fits between them
    assert spaces(wire(0, 5, 20, 5), wire(0, 6.2, 20, 6.2, net="B"))["total"] == 3


def test_sliver_too_narrow_for_a_wire_is_no_space():
    # gap 0.5: wider than 2c (some free copper-free strip) but under w + 2c, so it cannot hold a wire
    assert spaces(wire(0, 5, 20, 5), wire(0, 5.7, 20, 5.7, net="B"))["total"] == 2


def test_spaces_are_summed_over_layers_and_wires_count_on_their_own_layer():
    r = spaces(wire(0, 5, 20, 5), layers=("F.Cu", "B.Cu"))
    assert r["per_layer"] == {"F.Cu": 2, "B.Cu": 1} and r["total"] == 3


def test_vias_count_on_the_layers_they_span():
    # a row of vias 0.8 apart across the board, d 0.6: grown by c they touch, so they cut the layer in two
    vias = [(x * 0.8, 5.0, 0.6, frozenset({"F.Cu"})) for x in range(0, 26)]
    r = spaces(vias=vias, layers=("F.Cu", "B.Cu"))
    assert r["per_layer"] == {"F.Cu": 2, "B.Cu": 1}


def test_pads_are_copper_and_a_board_hole_is_no_space():
    pad = (((9, 4), (11, 4), (11, 6), (9, 6)), frozenset({"F.Cu"}))
    assert spaces(pads=[pad])["total"] == 1  # an island of copper inside one region: still one region
    ring = AREA.difference(box(5, -1, 6, 11))  # a slot across the whole board: two pieces of board
    assert ss.open_spaces(ring, ["F.Cu"], [], [], [], C, W)["total"] == 2


# ---------------------------------------------------------------- groups


def pad(ref, net, x, y, uuid=None):
    return rulesets.P(ref=ref, fp_uuid=uuid or ref, number="1", net=net, poly=[], cx=x, cy=y, r=0.5, minor=1.0,
                      cu=frozenset({"F.Cu"}))


def test_groups_two_pad_nets_between_two_footprints_close_on_both_ends():
    pads = [pad("U1", "A", 0, 0), pad("J1", "A", 10, 0),
            pad("U1", "B", 0, 1), pad("J1", "B", 10, 1),
            pad("U1", "C", 0, 10), pad("J1", "C", 10, 10),            # far from A and B on both ends
            pad("U1", "D", 0, 2), pad("J1", "D", 10, 2), pad("R1", "D", 5, 5),  # three pads: no member
            pad("U1", "E", 0, 3), pad("U1", "E", 0, 4)]               # one footprint: no member
    assert ss.groups_of(pads) == [["A", "B"]]


def test_groups_link_in_a_chain_and_need_both_ends_close():
    pads = [pad("U1", n, 0, 2 * i) for i, n in enumerate("ABC")]
    pads += [pad("J1", n, 10, 2 * i) for i, n in enumerate("ABC")]
    pads += [pad("U1", "F", 0, 7), pad("J1", "F", 10, 40)]  # close at U1 only
    assert ss.groups_of(pads) == [["A", "B", "C"]]


def test_groups_need_two_different_footprints():
    pads = [pad("U1", "A", 0, 0, "u"), pad("J1", "A", 10, 0, "j"), pad("U1", "B", 0, 1, "u"), pad("J1", "B", 10, 1, "j")]
    assert ss.groups_of(pads) == [["A", "B"]]
    assert ss.groups_of(pads, link_mm=0.5) == []


# ---------------------------------------------------------------- bundle breaks


def test_bundle_side_by_side_has_no_break():
    r = ss.bundle_breaks([["A", "B"]], [wire(0, 0, 10, 0), wire(0, 0.4, 10, 0.4, net="B")], C, W)
    assert (r["total"], r["crossings"], r["splits"], r["members_with_wire"]) == (0, 0, 0, 2)


def test_bundle_crossing_on_another_layer_counts_once():
    ws = [wire(0, 0, 10, 0), wire(0, 0.4, 10, 0.4, net="B"), wire(5, 0.4, 5, -1, net="B", layer="B.Cu")]
    r = ss.bundle_breaks([["A", "B"]], ws, C, W)
    assert (r["crossings"], r["splits"]) == (1, 0)


def test_bundle_split_when_a_member_leaves_its_mates():
    ws = [wire(0, 0, 10, 0), wire(0, 0.4, 2, 0.4, net="B"), wire(2, 0.4, 2, 8, net="B"), wire(2, 8, 10, 8, net="B")]
    r = ss.bundle_breaks([["A", "B"]], ws, C, W)
    assert r["splits"] == 2 and r["crossings"] == 0  # A is beside B on 2 of 10 mm, B on 2 of 18 mm


def test_bundle_unrouted_member_and_its_lone_mate_are_no_split():
    r = ss.bundle_breaks([["A", "B"]], [wire(0, 0, 10, 0)], C, W)
    assert (r["total"], r["members_with_wire"]) == (0, 1)


def test_bundle_wide_gap_is_not_side_by_side():
    r = ss.bundle_breaks([["A", "B"]], [wire(0, 0, 10, 0), wire(0, 1.0, 10, 1.0, net="B")], C, W)
    assert r["splits"] == 2  # gap 0.8 >= w + 2c = 0.6


def test_bundle_beside_means_no_wire_fits_between():
    ws = [wire(0, 0, 10, 0), wire(0, 0.6, 10, 0.6, net="B")]  # gap 0.4: over 1.25 c, under w + 2c
    assert ss.bundle_breaks([["A", "B"]], ws, C, W)["splits"] == 0
    assert ss.bundle_breaks([["A", "B"]], ws, C, W, beside_gap=1.25 * C)["splits"] == 2  # VERSION 1's test


def test_cross_points_touch_and_collinear():
    assert ss._cross_points(wire(0, 0, 2, 0), wire(2, 0, 2, 2)) == [(2.0, 0.0)]
    assert ss._cross_points(wire(0, 0, 4, 0), wire(2, 0, 6, 0)) == [(3.0, 0.0)]
    assert ss._cross_points(wire(0, 0, 4, 0), wire(0, 1, 4, 1)) == []
    assert ss._cross_points(wire(0, 0, 4, 0), wire(5, -1, 5, 1)) == []


# ---------------------------------------------------------------- ratios and reading


def test_ratios_version_over_designer_none_on_zero():
    r = ss.ratios({"open_spaces": 30, "bundle_breaks": 2, "side_by_side": 0.1, "wasted_mm2": 1.0, "via_spots": 4},
                  {"open_spaces": 20, "bundle_breaks": 0, "side_by_side": 0.2, "wasted_mm2": 2.0, "via_spots": 4})
    assert r == {"open_spaces": 1.5, "bundle_breaks": None, "side_by_side": 0.5, "wasted_mm2": 0.5, "via_spots": 1.0}
    assert set(ss.LOWER_BETTER) == set(ss.NUMBERS) and ss.LOWER_BETTER["side_by_side"] is False


HEAD = ('(kicad_pcb (version 20240108) (generator "pcbnew") (layers (0 "F.Cu" signal) (4 "In1.Cu" signal) '
        '(6 "In2.Cu" signal) (2 "B.Cu" signal) (25 "Edge.Cuts" user)) (net 0 "") (net 1 "A")\n')


def test_read_board_stack_and_via_spans():
    t = sexpr.parse(HEAD + '(via (at 1 1) (size 0.6) (drill 0.3) (layers "F.Cu" "B.Cu") (net 1) (uuid "v1"))'
                    '(via blind (at 2 2) (size 0.4) (drill 0.2) (layers "F.Cu" "In1.Cu") (net 1) (uuid "v2")))')
    L = ss.stack(t)
    assert L == ["F.Cu", "In1.Cu", "In2.Cu", "B.Cu"]
    v = ss.vias_of(t, L)
    assert v[0][3] == frozenset(L) and v[1][3] == frozenset({"F.Cu", "In1.Cu"}) and v[1][2] == 0.4


def test_read_board_refuses_old_format_parts_without_pads(tmp_path):
    p = tmp_path / "old.kicad_pcb"
    p.write_text(HEAD + '(module R_0603 (layer F.Cu) (at 5 5) (pad 1 smd rect (at 0 0) (size 1 1) (layers F.Cu))))')
    with pytest.raises(ValueError, match="no pad read"):
        ss.read_board(p)


def test_kicad_outline_of_a_fixture_board():
    raws = sorted((MAIN / "runs/fixtures").glob("*/raw.kicad_pcb"))[:1]
    if not raws or not Path(ss.KICAD_PYTHON).exists():
        pytest.skip("no fixture board or no KiCad python here")
    o = ss.outlines(raws)[str(raws[0])]
    from eval import geom
    bx = geom.outline_box(sexpr.parse_file(raws[0]))
    assert o["area"].area > 0
    if o["closed"] and bx is not None:
        assert o["area"].bounds == pytest.approx(bx, abs=0.05)


# ---------------------------------------------------------------- score, record, row block (release after e10)


def test_score_is_the_checks_mean_log2_with_side_by_side_inverted_and_clips():
    des = {"open_spaces": 10, "side_by_side": 0.5, "wasted_mm2": 4.0, "via_spots": 0, "bundle_breaks": 2}
    ver = {"open_spaces": 20, "side_by_side": 0.25, "wasted_mm2": 1.0, "via_spots": 7, "bundle_breaks": 100}
    s = ss.score(ver, des)
    # open 2x worse (+1), side half (+1), wasted 4x better (-2), via skipped (designer 0), breaks 50x clipped to 8 (+3)
    assert s["per"] == {"open_spaces": 1.0, "side_by_side": 1.0, "wasted_mm2": -2.0, "via_spots": None,
                        "bundle_breaks": 3.0}
    assert s["n_used"] == 4 and s["S"] == pytest.approx(0.75)
    assert ss.logq("side_by_side", 0.0, 0.4) == 3.0 and ss.logq("open_spaces", 0, 5) == -3.0
    assert ss.score(ver, {k: 0 for k in ss.NUMBERS})["S"] is None


def _records(tmp_path, *entries):
    """A records folder of one file whose boards are (board id, layout bytes, record) entries; the input path."""
    d = tmp_path / "rec"
    d.mkdir(exist_ok=True)
    boards = {b: {"layout_sha256": hashlib.sha256(lay).hexdigest(), "record": rec} for b, lay, rec in entries}
    (d / "s.json").write_text(json.dumps({"suite": "s", "boards": boards}))
    return d


def test_record_of_finds_the_record_by_the_layout_files_sha256(tmp_path):
    inp = tmp_path / "placed.kicad_pcb"
    rec = _rec(board="b1")
    d = _records(tmp_path, ("b1", b"L1", rec), ("b2", b"L2", _rec(board="b2", c_mm=0.3)))
    assert ss.record_of(inp, d) is None  # no layout file beside the board
    inp.with_suffix(".layout.json").write_bytes(b"other")
    assert ss.record_of(inp, d) is None  # a key with no record (smoke and hidden-test boards)
    inp.with_suffix(".layout.json").write_bytes(b"L1")
    assert ss.record_of(inp, d) == rec
    assert "error" in ss.row_block(inp, None, LAY, d)  # a record but no board tree: an error block, never a raise


def test_record_of_refuses_a_partial_record_and_a_key_held_by_two_different_records(tmp_path):
    inp = tmp_path / "input.kicad_pcb"
    inp.with_suffix(".layout.json").write_bytes(b"L")
    with pytest.raises(ValueError, match="not a structure record"):
        ss.record_of(inp, _records(tmp_path, ("b", b"L", {"c_mm": 0.2})))
    two = tmp_path / "two"
    two.mkdir()
    for i, c in enumerate((0.2, 0.3)):
        e = {"layout_sha256": hashlib.sha256(b"L").hexdigest(), "record": _rec(board=f"b{i}", c_mm=c)}
        (two / f"s{i}.json").write_text(json.dumps({"suite": f"s{i}", "boards": {f"b{i}": e}}))
    with pytest.raises(ValueError, match="two different structure records"):
        ss.record_of(inp, two)
    assert "two different" in ss.row_block(inp, None, LAY, two)["error"]  # an error block, never a raise
    same = tmp_path / "same"
    same.mkdir()
    for i in (0, 1):  # the same record under two board ids is one record
        e = {"layout_sha256": hashlib.sha256(b"L").hexdigest(), "record": _rec(board=f"b{i}")}
        (same / f"s{i}.json").write_text(json.dumps({"suite": f"s{i}", "boards": {f"b{i}": e}}))
    assert ss.record_of(inp, same)["c_mm"] == C


def test_row_block_is_none_without_a_record(tmp_path):
    assert ss.row_block(tmp_path / "input.kicad_pcb", None, LAY, _records(tmp_path)) is None


def _rec(**kw):
    polys = [{"outer": [[0, 0], [20, 0], [20, 10], [0, 10]], "holes": []}]
    return {"c_mm": C, "w_mm": W, "polys": polys, "groups": [], "outline": "closed",
            "designer": {"open_spaces": 2, "bundle_breaks": 0, "drawn": 1}} | kw  # drawn: VERSION 3 records


LAY = {"version": {"side_by_side": 0.0, "wasted_mm2": 0.0, "via_spots": 0},
       "designer": {"side_by_side": 0.5, "wasted_mm2": 1.0, "via_spots": 0}}


def test_block_scores_the_legal_tree_against_the_frozen_record():
    t = sexpr.parse(HEAD + '(segment (start 0 5) (end 20 5) (width 0.2) (layer "F.Cu") (net 1) (uuid "s1")))')
    b = ss.block(t, _rec(), LAY)
    assert "error" not in b and b["counts"] is False
    # VERSION 3 (owner's answer (a), 958e275a): open spaces, wasted gaps, via spots per connection drawn. HEAD has no
    # pad, so the version drew 0 connections: those three are undefined (None) and left out of S.
    assert b["drawn"] == {"version": 0, "designer": 1}
    assert b["detail"]["raw"]["open_spaces"] == 2 + 1 + 1 + 1  # F.Cu cut in two; In1, In2, B.Cu whole
    assert b["version"]["open_spaces"] is None and b["version"]["wasted_mm2"] is None
    assert b["designer"] == {"open_spaces": 2, "side_by_side": 0.5, "wasted_mm2": 1.0, "via_spots": 0,
                             "bundle_breaks": 0}
    # used: side only (version 0 -> 8); open and wasted undefined at drawn 0; via and breaks have designer 0
    assert b["ratio"]["open_spaces"] is None and b["S"] == pytest.approx(3.0) and b["n_used"] == 1


def test_block_never_raises():
    t = sexpr.parse(HEAD + ")")
    assert "error" in ss.block(t, _rec(polys="bad"), LAY)
    assert "no detail.layout" in ss.block(t, _rec(), None)["error"]
    assert "error" in ss.block(None, _rec(), LAY)


def test_connections_drawn_counts_pads_joined_by_their_own_nets_copper():
    pads = [pad("U1", "A", 0, 0), pad("J1", "A", 10, 0), pad("R1", "A", 5, 5),  # A: two of three joined -> 1
            pad("U1", "C", 0, 4), pad("J1", "C", 10, 4),                        # C: crossed by net X only -> 0
            pad("U1", "", 0, 6), pad("J1", "", 10, 6)]                          # no net name: not counted
    board = {"pad_list": pads, "wires": [wire(0, 0, 10, 0), wire(0, 4, 10, 4, net="X"), wire(0, 6, 10, 6, net="")],
             "vias": []}
    assert ss.connections_drawn(board) == 1
    # B: F.Cu wire, a via, a B.Cu wire to a pad on F.Cu only: no shared layer at the far pad until a via sits there
    pb = [pad("U1", "B", 0, 2), pad("J1", "B", 10, 2)]
    ws = [wire(0, 2, 5, 2, net="B"), wire(5, 2, 10, 2, net="B", layer="B.Cu")]
    span = frozenset({"F.Cu", "B.Cu"})
    one_via = [(5, 2, 0.6, span, "B")]
    assert ss.connections_drawn({"pad_list": pb, "wires": ws, "vias": one_via}) == 0
    assert ss.connections_drawn({"pad_list": pb, "wires": ws, "vias": one_via + [(10, 2, 0.6, span, "B")]}) == 1
    assert ss.per_connection({"open_spaces": 4, "wasted_mm2": 1.0, "via_spots": 2, "side_by_side": 3}, 2) == {
        "open_spaces": 2.0, "wasted_mm2": 0.5, "via_spots": 1.0, "side_by_side": 3}
    assert ss.per_connection({"open_spaces": 4}, 0) == {"open_spaces": None}


def test_area_of_rebuilds_the_outline_with_holes():
    a = ss.area_of([{"outer": [[0, 0], [10, 0], [10, 10], [0, 10]], "holes": [[[2, 2], [4, 2], [4, 4], [2, 4]]]}])
    assert a.area == pytest.approx(96.0)
    assert ss.area_of([]).is_empty


def test_frozen_records_cover_the_two_rs2_suites_with_one_key_a_board():
    recs = {f.stem: json.loads(f.read_text()) for f in sorted(ss.RECORDS.glob("*.json"))}
    assert sorted(recs) == ["dev-v2-rs2", "place-v2-rs2"]
    n = 0
    for suite, d in recs.items():
        man = MAIN / "eval/suites/rs" / suite / f"{suite}.json"
        assert d["suite"] == suite and d["manifest_sha256"] == hashlib.sha256(man.read_bytes()).hexdigest()
        assert d["tool_version"] == ss.VERSION == 3 and d["kicad"] == ss.KICAD_VERSION
        ids = [b["id"] for b in json.loads(man.read_text())["boards"]]
        assert sorted(d["boards"]) == sorted(ids)
        for b, e in d["boards"].items():
            lay = MAIN / "eval/suites/rs" / suite / b / "input.layout.json"
            assert e["layout_sha256"] == hashlib.sha256(lay.read_bytes()).hexdigest()
            assert e["record"]["board"] == b and ss.REC_KEYS <= set(e["record"])
            assert isinstance(e["record"]["designer"]["drawn"], int)
        n += len(d["boards"])
    idx = ss.index()
    assert n == 91 and len(idx) == 91 and all(v is not None for v in idx.values())


def test_no_tier_flag_or_rule_reads_the_structure_block():
    """The score counts for nothing: metrics writes detail.structure once and never reads it; compare.py, the
    publish and gain code never name it."""
    m = (MAIN / "eval/metrics.py").read_text()
    assert m.count('det["structure"]') == 1 and 'get("structure")' not in m and "['structure']" not in m
    for f in ("eval/compare.py", "eval/baselines/publish.py"):
        p = MAIN / f
        if p.is_file():
            assert "structure" not in p.read_text(), f
