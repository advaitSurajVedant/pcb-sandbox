"""e12 (pcb-932l): the tidiness numbers (eval.tidy.numbers) on made-up boards, the frozen records, the row block, and
the tidy_gain rule (eval.tidy.decide) per size band on made-up records."""
import json
from pathlib import Path
from types import SimpleNamespace

from eval import tidy

ROOT = Path(__file__).resolve().parents[2]


def pad(net, x, y):
    return SimpleNamespace(net=net, cx=x, cy=y)


def board(wires, vias=(), pads=()):
    return {"wires": list(wires), "vias": list(vias), "pad_list": list(pads)}


def test_straight_wire():
    b = board([(0, 0, 10, 0, 0.2, "F.Cu", "A")], pads=[pad("A", 0, 0), pad("A", 10, 0)])
    n = tidy.numbers(b, 0.2)
    assert (n["m1_vias"], n["m2_detour"], n["m3_bends_per_10mm"], n["m4_axis"], n["m7_one_layer"]) == (0, 1.0, 0.0, 1.0, 1.0)
    assert n["m5_side_by_side"] == 0.0 and n["m6_bundles"] == 0.0


def test_zigzag_adds_bends_and_detour():
    pads = [pad("A", 0, 0), pad("A", 10, 0)]
    z = board([(0, 0, 4, 0, 0.2, "F.Cu", "A"), (4, 0, 4, 2, 0.2, "F.Cu", "A"), (4, 2, 6, 2, 0.2, "F.Cu", "A"),
               (6, 2, 6, 0, 0.2, "F.Cu", "A"), (6, 0, 10, 0, 0.2, "F.Cu", "A")], pads=pads)
    n = tidy.numbers(z, 0.2)
    assert n["m3_bends_per_10mm"] == round(4 * 10 / 14, 3)
    assert n["m2_detour"] == 1.4


def test_via_counts_and_one_layer_share():
    pads = [pad("A", 0, 0), pad("A", 10, 0), pad("B", 0, 5), pad("B", 10, 5)]
    w = [(0, 0, 10, 0, 0.2, "F.Cu", "A"), (0, 5, 5, 5, 0.2, "F.Cu", "B"), (5, 5, 10, 5, 0.2, "B.Cu", "B")]
    n = tidy.numbers(board(w, vias=[(5, 5, 0.6, frozenset({"F.Cu", "B.Cu"}), "B"), (20, 20, 0.6, frozenset(), "")],
                           pads=pads), 0.2)
    assert (n["m1_vias"], n["m1_vias_per_net"], n["m7_one_layer"]) == (1, 0.5, 0.5)


def test_side_by_side_and_bundles():
    w = [(0, y, 10, y, 0.2, "F.Cu", net) for y, net in ((0, "A"), (0.5, "B"), (1.0, "C"))]
    n = tidy.numbers(board(w), 0.2)  # limit 3 x (0.2 + 0.2) = 1.2 mm: every pair is beside
    assert n["m5_side_by_side"] == 1.0 and n["m6_bundles"] == 1.0
    far = tidy.numbers(board([(0, 0, 10, 0, 0.2, "F.Cu", "A"), (0, 1.3, 10, 1.3, 0.2, "F.Cu", "B")]), 0.2)
    assert far["m5_side_by_side"] == 0.0
    other = tidy.numbers(board([(0, 0, 10, 0, 0.2, "F.Cu", "A"), (0, 0.5, 10, 0.5, 0.2, "B.Cu", "B")]), 0.2)
    assert other["m5_side_by_side"] == 0.0


def test_wide_wire_neighbour_beyond_grid_margin():
    # limit 3 x (1.5 + 0.2) = 5.1 mm: a neighbour 4.5 mm away is beside (the builder's 2 mm grid could miss it)
    n = tidy.numbers(board([(0, 0, 10, 0, 1.5, "F.Cu", "A"), (0, 4.5, 10, 4.5, 1.5, "F.Cu", "B")]), 0.2)
    assert n["m5_side_by_side"] == 1.0


def test_sides_one_above_one_below_two():
    assert tidy.dist(0.3, 0.5, "one_above") == 0.0 and abs(tidy.dist(0.7, 0.5, "one_above") - 0.2) < 1e-12
    assert tidy.dist(0.7, 0.5, "one_below") == 0.0 and abs(tidy.dist(0.3, 0.5, "one_below") - 0.2) < 1e-12
    assert abs(tidy.dist(0.3, 0.5, "two") - 0.2) < 1e-12
    assert tidy.SIDE["m1_vias_per_net"] == "one_above" and tidy.SIDE["m4_axis"] == "one_below"
    assert tidy.CHOSEN == ("m5_side_by_side", "m3_bends_per_10mm", "m6_bundles")
    assert all(tidy.SIDE[k] == "two" for k in tidy.CHOSEN)
    assert set(tidy.FLOORS) == set(tidy.CHOSEN) and all(set(v) == set(tidy.BANDS) for v in tidy.FLOORS.values())


def test_frozen_records_cover_both_suites_and_carry_band_c_designer():
    for suite, n in (("dev-v2-rs2", 56), ("place-v2-rs2", 35)):
        doc = json.loads((tidy.RECORDS / f"{suite}.json").read_text())
        st = json.loads((ROOT / doc["structure_records"]).read_text())["boards"]
        assert len(doc["boards"]) == n and set(doc["boards"]) == set(st)
        for b, e in doc["boards"].items():
            r = e["record"]
            assert e["layout_sha256"] == st[b]["layout_sha256"] and r["c_mm"] == st[b]["record"]["c_mm"]
            assert r["designer_source_sha256"] == st[b]["record"]["designer_source_sha256"]
            assert r["band"] in tidy.BANDS and set(tidy.KEYS) <= set(r["designer"])


def test_row_block_none_without_record_and_never_raises(tmp_path):
    assert tidy.row_block(tmp_path / "input.kicad_pcb", None) is None  # no layout file beside it
    b = tidy.block(None, {"band": "small", "c_mm": 0.2, "designer": {}})
    assert b["counts"] is False and "error" in b


def rec(clean=True, t0=True, t1=0, **nums):
    return {"clean": clean, "t0": t0, "t1": t1, "nums": nums}


CH = ("x", "y", "v")
FL = {"x": {"small": 0.01, "medium": 0.01, "large": 0.01}, "y": {"small": 0.01, "medium": 0.01, "large": 0.01},
      "v": {"small": 0.0, "medium": 0.0, "large": 0.0}}
BOARDS = ("a", "b", "c", "m1", "m2", "m3")
BAND = {"a": "small", "b": "small", "c": "small", "m1": "medium", "m2": "medium", "m3": "medium"}
DES = {b: {"x": 1.0, "y": 1.0, "v": 0.5} for b in BOARDS}


def side(small, medium=(1.5, 1.5, 0.5), **kw):
    out = {}
    for b in BOARDS:
        v = small if BAND[b] == "small" else medium
        out[b] = rec(**({"x": v[0], "y": v[1], "v": v[2]} | kw.get(b, {})))
    return out


def decide(bar, cand, mb=(0.9,) * 3, mc=(0.9,)):
    import eval.tidy as t

    old = t.SIDE.copy()
    t.SIDE.update({"x": "two", "y": "two", "v": "two"})
    try:
        return t.decide(bar, cand, DES, BAND, list(mb), list(mc), CH, FL)
    finally:
        t.SIDE.clear()
        t.SIDE.update(old)


def test_aa_reads_no():
    bar = [side((1.5, 1.5, 0.5))] * 3
    o = decide(bar, [side((1.5, 1.5, 0.5))])
    assert o["verdict"] == "no" and not o["closer_bands"] and not o["worse_bands"]


def test_closer_on_two_in_one_band_is_a_gain():
    bar = [side((1.5, 1.5, 0.5))] * 3
    o = decide(bar, [side((1.2, 0.8, 0.5))])
    assert o["verdict"] == "yes" and o["closer_bands"] == ["small"] and o["bands"]["small"]["closer"] == ["x", "y"]


def test_worse_in_another_band_reads_no():
    bar = [side((1.5, 1.5, 0.5))] * 3
    o = decide(bar, [side((1.2, 0.8, 0.5), medium=(1.5, 1.5, 0.9))])
    assert o["verdict"] == "no" and o["worse_bands"] == ["medium"] and o["closer_bands"] == ["small"]


def test_lost_board_new_short_and_t2_drop_read_no():
    bar = [side((1.5, 1.5, 0.5))] * 3
    o = decide(bar, [side((1.2, 0.8, 0.5), a={"clean": False})])
    assert o["verdict"] == "no" and o["lost"] == ["a"]
    o = decide(bar, [side((1.2, 0.8, 0.5), b={"t1": 2, "clean": False})])
    assert o["verdict"] == "no" and o["T0_T1_added"] == ["b"]
    o = decide(bar, [side((1.2, 0.8, 0.5))], mc=(0.89,))
    assert o["verdict"] == "no" and not o["conditions"]["mean_T2"]


def test_one_sided_below_the_designer_is_never_worse():
    import eval.tidy as t

    bar = [side((1.5, 1.5, 0.5))] * 3
    old = t.SIDE.copy()
    t.SIDE.update({"x": "two", "y": "two", "v": "one_above"})
    try:
        o = t.decide(bar, [side((1.2, 0.8, 0.1))], DES, BAND, [0.9] * 3, [0.9], CH, FL)
    finally:
        t.SIDE.clear()
        t.SIDE.update(old)
    assert o["bands"]["small"]["numbers"]["v"]["state"] == "even" and o["verdict"] == "yes"
