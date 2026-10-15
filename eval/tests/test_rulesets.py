"""e9: per-board rule sets (eval/rulesets.py; program.md Goal contract "Rule sets"). Board files are made here;
KiCad's reading of the written rules is checked by the e9 canaries."""
import json

import pytest

from eval import rulesets

U = "00000000-0000-4000-8000-0000000000"


def _board(pitch=0.5, pad_w=0.25, courtyard=True, nets=("A", "B", "C")):
    pads = "".join(
        f'(pad "{i + 1}" smd rect (at {(i - 1) * pitch:.4f} 0) (size {pad_w} 1) (layers "F.Cu" "F.Mask") '
        f'(net {i + 1} "{n}") (uuid "{U}{i + 10}"))' for i, n in enumerate(nets))
    crt = '(fp_rect (start -2 -2) (end 2 2) (layer "F.CrtYd") (uuid "' + U + '99"))' if courtyard else ""
    netlist = '(net 0 "")' + "".join(f'(net {i + 1} "{n}")' for i, n in enumerate(nets))
    return ('(kicad_pcb (version 20241229) (generator "pcbnew") (layers (0 "F.Cu" signal) (2 "B.Cu" signal)) '
            f'{netlist} (footprint "QFN" (layer "F.Cu") (uuid "{U}01") (at 10 10) '
            f'(property "Reference" "U1" (at 0 0) (layer "F.SilkS")) {crt} {pads}))')


def _pro(classes=None, patterns=(), rules=None):
    return {"board": {"design_settings": {"rules": dict(rules or {})}},
            "net_settings": {"classes": classes or [{"name": "Default", "priority": -1, "track_width": 0.25,
                                                     "clearance": 0.2, "via_diameter": 0.6, "via_drill": 0.4}],
                             "netclass_patterns": list(patterns)}}


def _make(tmp_path, board, pro):
    (tmp_path / "input.kicad_pcb").write_text(board)
    (tmp_path / "input.kicad_pro").write_text(json.dumps(pro))
    return rulesets.make(tmp_path / "input.kicad_pcb", tmp_path / "input.kicad_pro")


def test_band_limits():
    assert [rulesets.band(n) for n in (1, 120, 121, 250, 251)] == ["small", "small", "medium", "medium", "large"]


def test_board_rules_take_the_stricter_of_fab_and_board():
    br = rulesets.board_rules(_pro(rules={"min_track_width": 0.2, "min_clearance": 0.0,
                                          "min_copper_edge_clearance": 0.5, "min_via_annular_width": 0.1}))
    assert br["min_track_width"] == {"value": 0.2, "own": 0.2, "reason": "board's own stricter rule"}
    assert br["min_clearance"]["value"] == 0.15 and br["min_clearance"]["reason"] == "fab standard"
    assert br["min_copper_edge_clearance"]["value"] == 0.5
    assert br["min_via_annular_width"]["value"] == 0.13  # the board's looser 0.1 is not used
    assert br["min_via_diameter"]["value"] == 0.6 and br["min_through_hole_diameter"]["value"] == 0.3


def test_class_values_raise_to_minimums_and_fix_the_via_ring():
    br = rulesets.board_rules(_pro())
    cv = rulesets.class_values({"name": "Default", "track_width": 0.1, "clearance": 0.3, "via_diameter": 0.6,
                                "via_drill": 0.4}, br)
    assert cv["track_width"]["value"] == 0.15 and cv["track_width"]["reason"].startswith("raised")
    assert cv["clearance"]["value"] == 0.3 and cv["clearance"]["reason"] == "designer's class"
    assert cv["via_drill"]["value"] == 0.4 and cv["via_diameter"]["value"] == 0.66


def test_gap_of_shapes():
    def pad(shape, w, h, x, y, a=0.0):
        return rulesets.P(poly=rulesets._outline(shape, w, h, x, y, a))
    assert rulesets.gap(pad("circle", 1, 1, 0, 0), pad("circle", 1, 1, 2, 0)) == pytest.approx(1.0, abs=0.02)
    assert rulesets.gap(pad("rect", 1, 1, 0, 0), pad("rect", 1, 1, 0.5, 0)) == -1.0
    assert rulesets.gap(pad("rect", 0.25, 1, 0, 0), pad("rect", 0.25, 1, 0.5, 0)) == pytest.approx(0.25)
    assert rulesets.gap(pad("oval", 1, 2, 0, 0, 90), pad("oval", 1, 2, 0, 2)) == pytest.approx(0.5, abs=0.02)


def test_wide_class_gets_a_width_rule_and_a_neck_at_the_part(tmp_path):
    pro = _pro(classes=[{"name": "Default", "priority": -1, "track_width": 0.25, "clearance": 0.2},
                        {"name": "Power", "priority": -1, "track_width": 0.5, "clearance": 0.2}],
               patterns=[{"netclass": "Power", "pattern": "A"}])
    out, dru, rec = _make(tmp_path, _board(), pro)
    lines = dru.splitlines()
    assert lines[0] == "(version 1)"
    w = [i for i, s in enumerate(lines) if s.startswith('(rule "e9 width')]
    neck = [i for i, s in enumerate(lines) if '"e9 neck U1"' in s]
    assert len(w) == 2 and len(neck) == 1 and max(w) < neck[0]  # the part rule comes last: it wins
    assert "A.intersectsCourtyard('U1')" in lines[neck[0]] and "(min 0.15mm)" in lines[neck[0]]
    assert lines[w[0]] == ('(rule "e9 width 0.25mm (Default)" (condition "A.NetName == \'B\' || A.NetName == \'C\'") '
                           "(constraint track_width (min 0.25mm)))")
    assert "(Power)" in lines[w[1]] and "A.NetName == 'A'" in lines[w[1]] and "(min 0.5mm)" in lines[w[1]]
    assert rec["class_width_rules"] == [{"min": 0.25, "classes": ["Default"], "nets": 2},
                                        {"min": 0.5, "classes": ["Power"], "nets": 1}]
    part = rec["parts"][0]
    assert part["ref"] == "U1" and part["neck"] == 0.15  # gap 0.25 >= 0.2: the neck is worked out without R6
    assert part["clearance"] == 0.1 and part["pitch"] == 0.5 and "pin pitch" in part["clearance_reason"]  # R6
    assert out["board"]["design_settings"]["rules"]["min_clearance"] == 0.15
    assert rec["band"] == "small" and rec["pads"] == 3 and rec["pads_without_uuid"] == 0


def test_pads_closer_than_the_standard_gap_get_the_advanced_gap(tmp_path):
    _out, dru, rec = _make(tmp_path, _board(pitch=0.35), _pro())  # gap 0.10 < 0.15
    part = rec["parts"][0]
    assert part["clearance"] == 0.1 and "advanced" in part["clearance_reason"]
    assert (f"(condition \"{PAD_FORM}\") (constraint clearance (min 0.1mm))" in dru)


PAD_FORM = "(A.memberOfFootprint('U1') || B.memberOfFootprint('U1')) && A.Type != 'Zone' && B.Type != 'Zone'"


def test_part_clearance_never_reaches_zones_or_a_crossing_track(tmp_path):  # R8
    for board in (_board(pitch=0.35), _board(pitch=0.65, pad_w=0.4), _board(pitch=0.4, courtyard=False)):
        _out, dru, _rec = _make(tmp_path, board, _pro())
        rules = [ln for ln in dru.splitlines() if "constraint clearance" in ln and "e9 fine pitch" in ln]
        assert rules and all(f"(condition \"{PAD_FORM}\")" in ln for ln in rules)
        assert not any("intersectsCourtyard" in ln or "NetName" in ln for ln in rules)


def test_part_without_courtyard_falls_back_to_its_nets(tmp_path):
    pro = _pro(classes=[{"name": "Default", "priority": -1, "track_width": 0.5, "clearance": 0.2}])
    _out, dru, rec = _make(tmp_path, _board(pitch=0.4, courtyard=False), pro)  # gap 0.15 < 0.2
    part = rec["parts"][0]
    assert part["courtyard"] is False and part["clearance"] == 0.1 and part["neck"] == 0.15  # R6: pitch 0.4
    assert f"(condition \"{PAD_FORM}\")" in dru and "clearance_nets" not in part  # R8: the clearance by its pads
    assert "(rule \"e9 neck U1\" (condition \"A.NetName == 'A' || A.NetName == 'B' || A.NetName == 'C'\")" in dru
    assert rec["no_courtyard"] == ["U1"]


def test_default_outranking_a_named_class_gives_the_width(tmp_path):
    pro = _pro(classes=[{"name": "Default", "priority": -1, "track_width": 0.25, "clearance": 0.2},
                        {"name": "Power", "priority": 0, "track_width": 0.5, "clearance": 0.2}],
               patterns=[{"netclass": "Power", "pattern": "A"}])
    _out, dru, rec = _make(tmp_path, _board(), pro)
    assert rec["class_width_rules"] == [{"min": 0.25, "classes": ["Default"], "nets": 3}] and "0.5mm" not in dru


def test_fine_pitch_part_gets_the_advanced_gap_at_its_pins(tmp_path):  # R6
    _out, dru, rec = _make(tmp_path, _board(pitch=0.65, pad_w=0.4), _pro())  # gap 0.25 >= 0.2, pitch 0.65
    part = rec["parts"][0]
    assert part["clearance"] == 0.1 and part["pitch"] == 0.65 and "neck" not in part
    assert f"(condition \"{PAD_FORM}\") (constraint clearance (min 0.1mm))" in dru
    _out, dru, rec = _make(tmp_path, _board(pitch=0.8, pad_w=0.4), _pro())  # 0.8 mm is not fine pitch
    assert rec["parts"] == [] and "fine pitch" not in dru
    _out, dru, rec = _make(tmp_path, _board(pitch=0.65, pad_w=0.4, courtyard=False), _pro())
    assert f"(condition \"{PAD_FORM}\")" in dru


def test_pitch_skips_copies_of_one_pad():
    def p(n, x):
        return rulesets.P(number=n, cx=x, cy=0.0, cu=frozenset({"F.Cu"}))
    assert rulesets.pitch([p("1", 0), p("2", 1.27), p("9", 3), p("9", 3.3)]) == pytest.approx(1.27)
    assert rulesets.pitch([p("1", 0)]) is None


def test_no_exception_when_the_class_fits(tmp_path):
    _out, dru, rec = _make(tmp_path, _board(pitch=1.27, pad_w=0.6), _pro())
    assert rec["parts"] == [] and "e9 neck" not in dru and "fine pitch" not in dru
