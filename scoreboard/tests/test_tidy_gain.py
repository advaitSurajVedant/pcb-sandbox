"""pcb-932l: the tidiness numbers (scoreboard/tools/tidy_numbers.py) on made-up boards and the tidy_gain word
(scoreboard/tools/tidy_gain.decide) on made-up records."""
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scoreboard" / "tools"))
import tidy_gain  # noqa: E402
from tidy_numbers import numbers  # noqa: E402


def pad(net, x, y):
    return SimpleNamespace(net=net, cx=x, cy=y)


def board(wires, vias=(), pads=()):
    return {"wires": list(wires), "vias": list(vias), "pad_list": list(pads)}


def test_straight_wire():
    b = board([(0, 0, 10, 0, 0.2, "F.Cu", "A")], pads=[pad("A", 0, 0), pad("A", 10, 0)])
    n = numbers(b, 0.2)
    assert (n["m1_vias"], n["m2_detour"], n["m3_bends_per_10mm"], n["m4_axis"], n["m7_one_layer"]) == (0, 1.0, 0.0, 1.0, 1.0)
    assert n["m5_side_by_side"] == 0.0 and n["m6_bundles"] == 0.0


def test_zigzag_adds_bends_and_detour():
    pads = [pad("A", 0, 0), pad("A", 10, 0)]
    z = board([(0, 0, 4, 0, 0.2, "F.Cu", "A"), (4, 0, 4, 2, 0.2, "F.Cu", "A"), (4, 2, 6, 2, 0.2, "F.Cu", "A"),
               (6, 2, 6, 0, 0.2, "F.Cu", "A"), (6, 0, 10, 0, 0.2, "F.Cu", "A")], pads=pads)
    n = numbers(z, 0.2)
    assert n["m3_bends_per_10mm"] == round(4 * 10 / 14, 3)
    assert n["m2_detour"] == 1.4


def test_via_counts_and_one_layer_share():
    pads = [pad("A", 0, 0), pad("A", 10, 0), pad("B", 0, 5), pad("B", 10, 5)]
    w = [(0, 0, 10, 0, 0.2, "F.Cu", "A"), (0, 5, 5, 5, 0.2, "F.Cu", "B"), (5, 5, 10, 5, 0.2, "B.Cu", "B")]
    n = numbers(board(w, vias=[(5, 5, 0.6, frozenset({"F.Cu", "B.Cu"}), "B"), (20, 20, 0.6, frozenset(), "")], pads=pads), 0.2)
    assert (n["m1_vias"], n["m1_vias_per_net"], n["m7_one_layer"]) == (1, 0.5, 0.5)


def test_side_by_side_and_bundles():
    w = [(0, y, 10, y, 0.2, "F.Cu", net) for y, net in ((0, "A"), (0.5, "B"), (1.0, "C"))]
    n = numbers(board(w), 0.2)  # limit 3 x (0.2 + 0.2) = 1.2 mm: every pair is beside
    assert n["m5_side_by_side"] == 1.0 and n["m6_bundles"] == 1.0
    far = numbers(board([(0, 0, 10, 0, 0.2, "F.Cu", "A"), (0, 1.3, 10, 1.3, 0.2, "F.Cu", "B")]), 0.2)
    assert far["m5_side_by_side"] == 0.0
    other_layer = numbers(board([(0, 0, 10, 0, 0.2, "F.Cu", "A"), (0, 0.5, 10, 0.5, 0.2, "B.Cu", "B")]), 0.2)
    assert other_layer["m5_side_by_side"] == 0.0


def test_wide_wire_neighbour_beyond_grid_margin():
    # limit 3 x (1.5 + 0.2) = 5.1 mm: a neighbour 4.5 mm away is beside (the builder's 2 mm grid could miss it)
    n = numbers(board([(0, 0, 10, 0, 1.5, "F.Cu", "A"), (0, 4.5, 10, 4.5, 1.5, "F.Cu", "B")]), 0.2)
    assert n["m5_side_by_side"] == 1.0


def rec(clean=True, t0=True, t1=0, **nums):
    return {"clean": clean, "t0": t0, "t1": t1, "nums": nums}


CH = {"x": ("two", 0.01), "y": ("two", 0.01), "v": ("one", 0.0)}
DES = {b: {"x": 1.0, "y": 1.0, "v": 0.5} for b in "abc"}


def side(vals, **kw):
    return {b: rec(**({"x": vals[0], "y": vals[1], "v": vals[2]} | kw.get(b, {}))) for b in "abc"}


def test_aa_reads_no():
    bar = [side((1.5, 1.5, 0.5))] * 3
    o = tidy_gain.decide(bar, [side((1.5, 1.5, 0.5))], DES, [0.9] * 3, [0.9], CH)
    assert o["verdict"] == "no" and not o["closer"] and not o["worse"]


def test_closer_on_two_is_a_gain():
    bar = [side((1.5, 1.5, 0.5))] * 3
    o = tidy_gain.decide(bar, [side((1.2, 0.8, 0.5))], DES, [0.9] * 3, [0.9], CH)
    assert o["verdict"] == "yes" and o["closer"] == ["x", "y"]


def test_worse_on_one_and_lost_board_read_no():
    bar = [side((1.5, 1.5, 0.5))] * 3
    o = tidy_gain.decide(bar, [side((1.2, 0.8, 0.7))], DES, [0.9] * 3, [0.9], CH)
    assert o["verdict"] == "no" and o["worse"] == ["v"]
    lost = side((1.2, 0.8, 0.5), a={"clean": False})
    o = tidy_gain.decide(bar, [lost], DES, [0.9] * 3, [0.9], CH)
    assert o["verdict"] == "no" and o["lost"] == ["a"]
    o = tidy_gain.decide(bar, [side((1.2, 0.8, 0.5))], DES, [0.9] * 3, [0.89], CH)
    assert o["verdict"] == "no" and not o["conditions"]["mean_T2"]


def test_one_sided_below_designer_is_never_worse():
    bar = [side((1.5, 1.5, 0.5))] * 3
    o = tidy_gain.decide(bar, [side((1.2, 0.8, 0.1))], DES, [0.9] * 3, [0.9], CH)
    assert o["numbers"]["v"]["state"] == "even" and o["verdict"] == "yes"


def test_new_t1_reads_no():
    bar = [side((1.5, 1.5, 0.5))] * 3
    o = tidy_gain.decide(bar, [side((1.2, 0.8, 0.5), b={"t1": 2, "clean": False})], DES, [0.9] * 3, [0.9], CH)
    assert o["verdict"] == "no" and o["T0_T1_added"] == ["b"]
