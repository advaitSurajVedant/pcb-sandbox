from pathlib import Path

from router.bundle_core import draw, model, stubs
from router.bundle_core.ids import board_ids


def test_board_ids_cover_the_harness_s0_layout():
    ids = board_ids(Path("/x/run/dev-v2-rs2/pcbench__B/s0/input.kicad_pcb"))
    assert ids[:2] == ["s0", "pcbench__s0"] and "pcbench__B" in ids
    assert "B1" in board_ids(Path("/x/B1/input.kicad_pcb"))


def test_frees_room_drops_the_lane_that_walls_a_pad_in():
    pads = [((2.8, 4.8, 3.2, 5.2), ["F.Cu"]), ((6.8, 4.8, 7.2, 5.2), ["F.Cu"])]
    d = {"width": 0.2, "clearance": 0.2, "netcls": {}, "obstacles": pads, "keepouts": [], "edges": [],
         "bbox": (0, 0, 20, 20), "via": None}
    ck = model.Checker(d)
    wall = {"net": "B", "layer": "F.Cu", "poly": [(5.0, -1.0), (5.0, 21.0)], "conn": "w", "width": 0.2}
    ck.keep_lane(wall["poly"], "F.Cu", "B")
    ix = stubs.Index(ck)
    conn = {"id": "c", "net": "A", "a": (3.0, 5.0), "b": (7.0, 5.0)}
    lanes = [wall]
    gone = draw.frees_room(d, ck, ix, lanes, [], [], [conn])
    assert gone == {"w"} and [ln["conn"] for ln in lanes] == ["c"]


def test_frees_room_remakes_the_dropped_connection_round_the_new_lane():
    pads = [((2.8, 4.8, 3.2, 5.2), ["F.Cu"]), ((6.8, 4.8, 7.2, 5.2), ["F.Cu"]),
            ((2.8, 12.8, 3.2, 13.2), ["F.Cu"]), ((12.8, 12.8, 13.2, 13.2), ["F.Cu"])]
    d = {"width": 0.2, "clearance": 0.2, "netcls": {}, "obstacles": pads, "keepouts": [], "edges": [],
         "bbox": (0, 0, 20, 20), "via": None}
    ck = model.Checker(d)
    wall = {"net": "B", "layer": "F.Cu", "poly": [(5.0, -1.0), (5.0, 21.0)], "conn": "w", "width": 0.2}
    ck.keep_lane(wall["poly"], "F.Cu", "B")
    ix = stubs.Index(ck)
    conn = {"id": "c", "net": "A", "a": (3.0, 5.0), "b": (7.0, 5.0)}
    wc = {"id": "w", "net": "B", "a": (3.0, 13.0), "b": (13.0, 13.0)}
    stat = {}
    lanes = [wall]
    gone = draw.frees_room(d, ck, ix, lanes, [], [], [conn], {"c": conn, "w": wc}, stat)
    assert gone == set() and stat["freed_made"] == 1 and stat["dropped_remade"] == 1
    assert {ln["conn"] for ln in lanes} == {"c", "w"}
