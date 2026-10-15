"""eval/layout.py: the four layout numbers on small made-up boards (c = 0.2 mm, wires 0.2 mm wide)."""
import json
import math

import pytest

from eval import layout, sexpr

HEAD = '(kicad_pcb (version 20240108) (generator "pcbnew") (net 0 "") (net 1 "A") (net 2 "B")\n'


def seg(x1, y1, x2, y2, net=1, layer="F.Cu", w=0.2):
    return f'(segment (start {x1} {y1}) (end {x2} {y2}) (width {w}) (layer "{layer}") (net {net}) (uuid "u"))\n'


def via(x, y, net=1):
    return f'(via (at {x} {y}) (size 0.6) (drill 0.3) (layers "F.Cu" "B.Cu") (net {net}) (uuid "v"))\n'


def nums(*items, c=0.2, required=2):
    return layout.numbers(sexpr.parse(HEAD + "".join(items) + ")"), c, required)


def test_side_by_side_at_up_to_1_25_c():
    n = nums(seg(0, 0, 10, 0), seg(0, 0.42, 10, 0.42, net=2))  # gap 0.22 <= 0.25
    assert n["side_by_side"] == pytest.approx(1.0) and n["wasted_mm2"] == 0


def test_wasted_gap_between_1_25_c_and_width_plus_2c():
    n = nums(seg(0, 0, 10, 0), seg(0, 0.5, 10, 0.5, net=2))  # gap 0.3: wasted 10 x (0.3 - 0.2)
    assert n["side_by_side"] == 0 and n["wasted_mm2"] == pytest.approx(1.0)
    n = nums(seg(0, 0, 10, 0), seg(0, 0.9, 10, 0.9, net=2))  # gap 0.7 > 0.6: room for another wire
    assert n["side_by_side"] == 0 and n["wasted_mm2"] == 0


def test_no_pair_same_net_other_layer_or_angle():
    assert nums(seg(0, 0, 10, 0), seg(0, 0.42, 10, 0.42))["side_by_side"] == 0
    assert nums(seg(0, 0, 10, 0), seg(0, 0.42, 10, 0.42, net=2, layer="B.Cu"))["side_by_side"] == 0
    y = 0.42 + 10 * math.tan(math.radians(5))
    assert nums(seg(0, 0, 10, 0), seg(0, 0.42, 10, y, net=2))["side_by_side"] == 0
    assert nums(seg(0, 0, 10, 0), seg(10, 0.42, 0, 0.42, net=2))["side_by_side"] == pytest.approx(1.0)  # reversed


def test_partial_overlap_and_tapered_gap():
    assert nums(seg(0, 0, 10, 0), seg(5, 0.42, 15, 0.42, net=2))["side_by_side"] == pytest.approx(0.5)
    n = nums(seg(0, 0, 10, 0), seg(0, 0.4, 10, 0.6, net=2))  # gap 0.2 -> 0.4 along x
    assert n["side_by_side_mm"] == pytest.approx(5.0, abs=0.01)  # the slanted wire, measured along itself
    assert n["wasted_mm2"] == pytest.approx(7.5 * (0.325 - 0.2))


def test_via_spots_chain_within_1_5_mm():
    n = nums(via(0, 0), via(1.0, 0), via(2.4, 0, net=2), via(5, 0))
    assert n["vias"] == 4 and n["via_spots"] == 2


def test_area_per_join_and_arcs():
    n = nums(seg(0, 0, 10, 0), required=2)
    assert n["area_per_join_mm2"] == pytest.approx(10 * 0.4 / 2) and n["wire_mm"] == pytest.approx(10)
    arc = '(arc (start 0 0) (mid 5 5) (end 10 0) (width 0.2) (layer "F.Cu") (net 1) (uuid "a"))\n'
    assert nums(arc)["wire_mm"] == pytest.approx(2 * math.hypot(5, 5), abs=1e-4)
    assert nums(seg(0, 0, 1, 0), required=0)["area_per_join_mm2"] is None


def test_c_of_takes_the_larger_of_board_min_and_smallest_class():
    def rules(board, *cls):
        return {"board_rules": {"min_clearance": {"value": board}},
                "classes": [{"name": f"k{i}", "clearance": {"value": v}} for i, v in enumerate(cls)]}
    assert layout.c_of(rules(0.15, 0.1778, 0.2)) == pytest.approx(0.1778)
    assert layout.c_of(rules(0.2, 0.15)) == pytest.approx(0.2)
    assert layout.c_of(rules(0.15)) == pytest.approx(0.15)


def test_layout_of_reads_the_frozen_record(tmp_path):
    inp = tmp_path / "input.kicad_pcb"
    assert layout.layout_of(inp) is None
    (tmp_path / "input.layout.json").write_text(json.dumps({"c_mm": 0.2, "required": 3, "designer": {"vias": 1}}))
    assert layout.layout_of(inp)["required"] == 3
    (tmp_path / "input.layout.json").write_text(json.dumps({"c_mm": 0.2}))
    with pytest.raises(ValueError):
        layout.layout_of(inp)
