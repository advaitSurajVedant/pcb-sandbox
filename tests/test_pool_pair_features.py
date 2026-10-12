"""pcb-lx9l: feature functions on a made-up board of 3 parts, values checked by hand."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import pool_pair_features as m  # noqa: E402

# parts: A free front, B free back, C fixed front. Courtyards in mm.
DATA = {
    "area": 100.0,
    "parts": [
        {"ref": "A", "side": 0, "bbox": [0, 0, 2, 2]},
        {"ref": "B", "side": 1, "bbox": [3, 0, 5, 2]},      # 1 mm right of A
        {"ref": "C", "side": 0, "bbox": [50, 50, 52, 52]},  # fixed, far away
    ],
    "pads": [
        {"ref": "A", "net": "N1", "x": 1, "y": 1, "layers": [0]},
        {"ref": "B", "net": "N1", "x": 4, "y": 1, "layers": [1]},
        {"ref": "C", "net": "N1", "x": 51, "y": 51, "layers": [0]},
        {"ref": "A", "net": "N2", "x": 1, "y": 1.5, "layers": [0]},
        {"ref": "B", "net": "N2", "x": 4, "y": 2, "layers": [1]},
        {"ref": "B", "net": "", "x": 9, "y": 9, "layers": [1]},
        {"ref": "C", "net": "N3", "x": 51, "y": 51, "layers": [0]},  # 1-pad net
    ],
}
FIXED = {"C"}


def test_hpwl():
    assert m.f1(DATA) == (50 + 50) + (3 + 0.5)       # N1 and N2; N3 has 1 pad, "" ignored
    assert m.f1(DATA, {"N2"}) == 3.5                  # restricted set
    assert m.f1(DATA, set()) == 0


def test_free_parts_only():
    assert m.f3(DATA, FIXED) == (5 * 2) / 100.0       # bbox of A and B only; C must not widen it
    assert m.f3(DATA, set()) > 0.5                    # wrong set (C free) would give a very different value
    assert m.f5(DATA, FIXED) == 1
    assert m.f5(DATA, {"B"}) == 0                     # B fixed -> no free part on back


def test_f4_median_nearest():
    # A -> B 1.0; B -> A 1.0; C is fixed (not in the median) -> median 1.0
    assert m.f4(DATA, FIXED) == 1.0
    # free = B, C (A fixed): B -> A 1.0 (fixed parts are neighbours), C -> B hypot(45, 48); median = their mean
    import math
    assert abs(m.f4(DATA, {"A"}) - (1.0 + math.hypot(45, 48)) / 2) < 1e-9


def test_f6_window():
    # front layer: N1 (1,1), N2 (1,1.5), N1 again (51,51), N3 (51,51): window around A holds 2 nets, around C 2 nets
    assert m.f6(DATA) == 2
    d1 = {"pads": [{"net": "X", "x": 0, "y": 0, "layers": [0]}, {"net": "Y", "x": 5.1, "y": 0, "layers": [0]}]}
    assert m.f6(d1) == 1                              # 5.1 mm apart: not in one 5 mm window
    d2 = {"pads": [{"net": "X", "x": 0, "y": 0, "layers": [0]}, {"net": "Y", "x": 4.9, "y": 4.9, "layers": [1]}]}
    assert m.f6(d2) == 1                              # different layers do not add


def test_open_nets_and_direction():
    drc = {"unconnected_items": [{"items": [{"description": "PTH pad 1 [/DIG4] of Q4"},
                                            {"description": "SMD pad 2 [GND] of C1"}]}]}
    assert m.open_nets_from_drc(drc) == {"/DIG4", "GND"}
    assert m.direction("f1", 9.0, 10.0) is True
    assert m.direction("f1", 9.5, 10.0) is False
    assert m.direction("f1", 0.0, 0.0) is False
    assert m.direction("f5", 2, 1) is True
    assert m.direction("f1", None, 1) is None
    assert m.separates([True] * 12 + [False] * 4, [True] * 2 + [False] * 4) is True
    assert m.separates([True] * 11 + [False] * 5, [False] * 6) is False
    assert m.separates([True] * 16, [True] * 3 + [False] * 3) is False
