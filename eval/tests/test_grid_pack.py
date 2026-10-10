"""The grid-packing baseline (eval/grid_pack.py) and its source in eval/place_suite.py. e6 draft. pcbnew and
kicad-cli run for real on the P0 fixture board; no routing."""
from __future__ import annotations

import copy
import json
import re
import shutil

import pytest

from eval import e2e, geom, grid_pack, place_suite, placement, sexpr
from eval.tests import p0_fixtures
from eval.tests.test_e2e import Scorer, _suite


@pytest.fixture(scope="module")
def fx(tmp_path_factory):
    return p0_fixtures.build(tmp_path_factory.mktemp("p0grid"))


def _natural(ref: str):
    m = re.match(r"([^0-9]*)([0-9]*)(.*)", ref)
    assert m is not None
    return (m.group(1), int(m.group(2)) if m.group(2) else -1, m.group(3))


def _ats(board, uuids):
    return {placement.fp_uuid(fp): placement.fp_at(fp) for fp in placement.footprints(sexpr.parse_file(board))
            if placement.fp_uuid(fp) in uuids}


def _fixed_plus(fx, path, ref="U1"):
    """fixed.json with one more fixed part. The fixture's rows do not fit as they are: U1, a 21 mm valve socket and
    the last part in reference order, finds no place after the six parts before it on this 52 x 46 mm board."""
    fixed = json.loads(fx["fixed"].read_text())
    fps = [fp for fp in placement.footprints(sexpr.parse_file(fx["cases"]["input"])) if geom.ref_of(fp) == ref]
    assert len(fps) == 1
    fixed["fixed"].append({"uuid": placement.fp_uuid(fps[0]), "ref": ref, "reason": "test: too large for the rows"})
    path.write_text(json.dumps(fixed))
    return path


def test_grid_packing_is_a_legal_placement_in_reference_order(fx, tmp_path):
    inp = e2e.copy_board(fx["cases"]["input"], tmp_path / "input.kicad_pcb")
    out, fixed = tmp_path / "placed.kicad_pcb", _fixed_plus(fx, tmp_path / "fixed.json")
    r = grid_pack.pack(inp, fixed, out)
    assert r["status"] == "ok" and r["placed"] == out and out.is_file()
    det = r["detail"]
    assert det["placed"] == det["free"] == 6 and det["rows"] >= 1
    shutil.copyfile(inp.with_suffix(".kicad_pro"), out.with_suffix(".kicad_pro"))
    p0 = placement.check(inp, out, fixed, workdir=tmp_path)
    assert p0["P0_ok"] is True, p0["reasons"][:5]
    assert p0["free"] == det["free"] + len(det["no_extent"])
    # reference order, rows from the top, left to right, the cursor never going back
    spots = det["spots"]
    assert [s[0] for s in spots] == sorted((s[0] for s in spots), key=_natural)
    assert all((a[2], a[1]) < (b[2], b[1]) for a, b in zip(spots, spots[1:]))
    # every free part left its place below the outline; rotations are the input's
    fixed_u = placement.load_fixed(fixed)
    free = {u for u in map(placement.fp_uuid, placement.footprints(sexpr.parse_file(inp))) if u not in fixed_u}
    before, after = _ats(inp, free), _ats(out, free)
    assert len(free) == 6 and all(before[u][:2] != after[u][:2] and before[u][2] == after[u][2] for u in free)


# First fit (comms/rfc/2026-10-09-grid-packing-no-fit.md, answer B; pcb-n03 step 2c-2a). STRICT_SPOTS are the spots of
# the strict rule ("the cursor never goes back") on the fixture with U1 fixed, recorded with the packer before the
# first-fit edit (runs/referee/p0/fixture_spots.py strict): three rows, R4 alone in the third.
STRICT_SPOTS = [["C1", 135.065, 90.67, "F"], ["C2", 146.1525, 90.67, "F"], ["R1", 153.8425, 90.67, "F"],
                ["R2", 135.065, 101.755, "F"], ["R3", 145.375, 101.755, "F"], ["R4", 135.065, 105.345, "F"]]
BAND_Y = 105.0   # between the second row's lower edge (104.845) and the third row (105.345)
# R4's spot from the second scan on the band board, as the packer gave it (runs/referee/p0/fixture_spots.py firstfit):
# C2's x in the top row, 8 steps of 0.5 mm below that row's top. The top row is 10.585 mm high and R4's box about
# 9.8 x 3.1 mm (from STRICT_SPOTS' steps), so this is a hole the row left under its shorter parts.
FIRST_FIT_R4 = [146.1525, 94.67]


def _band_keepout(board, y_top: float = BAND_Y):
    """A second rule area that forbids footprints: a copy of the fixture's keep-out with new corners, over the whole
    width of the board from y_top down. No row can start at or below y_top."""
    tree = sexpr.parse_file(board)
    zones = []
    for z in sexpr.children(tree, "zone"):
        k = sexpr.find(z, "keepout")
        if k is not None and sexpr.atom(sexpr.find(k, "footprints")) == "not_allowed":
            zones.append(z)
    assert len(zones) == 1
    z = copy.deepcopy(zones[0])
    sexpr.find(z, "uuid")[1] = sexpr.Q("00000000-0000-4000-8000-0000000000b1")
    pts = sexpr.find(sexpr.find(z, "polygon"), "pts")
    pts[1:] = [["xy", f"{x:g}", f"{y:g}"] for x, y in ((120, y_top), (175, y_top), (175, 138), (120, 138))]
    tree.insert(tree.index(zones[0]) + 1, z)
    board.write_text(sexpr.dump(tree) + "\n")
    return board


def test_first_fit_leaves_a_board_that_fits_under_the_strict_rule_as_it_was(fx, tmp_path):
    inp = e2e.copy_board(fx["cases"]["input"], tmp_path / "input.kicad_pcb")
    r = grid_pack.pack(inp, _fixed_plus(fx, tmp_path / "fixed.json"), tmp_path / "placed.kicad_pcb")
    det = r["detail"]
    assert r["status"] == "ok" and det["second_scan"] == [] and det["spots"] == STRICT_SPOTS
    r4 = STRICT_SPOTS[5]
    assert det["rows"] == 3 and det["cursor"][1] == r4[2] and det["cursor"][0] > r4[1]


def test_first_fit_part_with_no_position_after_the_cursor_takes_the_first_free_one_from_the_top_left(fx, tmp_path):
    inp = _band_keepout(e2e.copy_board(fx["cases"]["input"], tmp_path / "input.kicad_pcb"))
    out, fixed = tmp_path / "placed.kicad_pcb", _fixed_plus(fx, tmp_path / "fixed.json")
    r = grid_pack.pack(inp, fixed, out)
    det = r["detail"]
    assert r["status"] == "ok" and det["placed"] == det["free"] == 6
    # the five parts before R4 are where the strict rule puts them; R4's own row is forbidden now, and so is every
    # row below it: no position at or after the cursor
    assert det["spots"][:5] == STRICT_SPOTS[:5] and det["second_scan"] == ["R4"]
    r3, (ref, x, y, _side) = STRICT_SPOTS[4], det["spots"][5]
    # the second scan's spot: before the cursor, in a row PITCH_MM steps below the top row, and the pinned one
    assert ref == "R4" and (y, x) < (r3[2], r3[1])
    steps = (y - STRICT_SPOTS[0][2]) / grid_pack.PITCH_MM
    assert abs(steps - round(steps)) < 1e-6
    assert [x, y] == FIRST_FIT_R4
    # the cursor stayed where R3 left it: R3's right edge plus the gap, in R3's row
    width = r3[1] - STRICT_SPOTS[3][1] - grid_pack.GAP_MM
    assert det["cursor"] == [round(r3[1] + width + grid_pack.GAP_MM, 4), r3[2]] and det["rows"] == 2
    shutil.copyfile(inp.with_suffix(".kicad_pro"), out.with_suffix(".kicad_pro"))
    p0 = placement.check(inp, out, fixed, workdir=tmp_path)
    assert p0["P0_ok"] is True, p0["reasons"][:5]


def test_first_fit_no_position_anywhere_is_still_no_fit(fx, tmp_path):
    # the band board with U1 free: R4 goes to its second-scan spot, then the 21 mm U1 has no position on either scan
    inp = _band_keepout(e2e.copy_board(fx["cases"]["input"], tmp_path / "input.kicad_pcb"))
    r = grid_pack.pack(inp, fx["fixed"], tmp_path / "placed.kicad_pcb")
    assert r["status"] == "no fit" and r["placed"] is None and not (tmp_path / "placed.kicad_pcb").exists()
    det = r["detail"]
    assert (det["error"], det["first_unplaced"], det["placed"], det["free"]) == ("rows do not fit", "U1", 6, 7)
    assert det["second_scan"] == ["R4"] and det["spots"][5][1:3] == FIRST_FIT_R4


def test_rows_that_do_not_fit_write_no_board(fx, tmp_path):
    inp = e2e.copy_board(fx["cases"]["input"], tmp_path / "input.kicad_pcb")
    r = grid_pack.pack(inp, fx["fixed"], tmp_path / "placed.kicad_pcb")
    assert r["status"] == "no fit" and r["placed"] is None and not (tmp_path / "placed.kicad_pcb").exists()
    det = r["detail"]
    assert (det["error"], det["first_unplaced"], det["placed"], det["free"]) == ("rows do not fit", "U1", 6, 7)


def test_runner_grid_source_counts_a_board_that_does_not_fit_as_a_p0_failure(fx, tmp_path):
    man, root = _suite(tmp_path, fx, ids=("fits", "nofit", "empty"))
    _fixed_plus(fx, root / "fits" / "fixed.json")
    out = tmp_path / "out" / "grid" / "place-test"
    s = Scorer()
    a = place_suite.run("grid", "grid", manifest=man, boards_root=root, out_root=tmp_path / "out", score_fn=s)
    calls = {c["board"]: c for c in s.calls}
    placed = out / "fits" / "place" / "placed.kicad_pcb"
    assert calls["fits"]["placed"] == placed and placed.is_file() and calls["fits"]["void"] is None
    assert placed.with_suffix(".kicad_pro").read_bytes() == (root / "fits" / "input.kicad_pro").read_bytes()
    assert calls["nofit"]["placed"] is None
    assert calls["nofit"]["void"] == "grid packing no fit: rows do not fit (6 of 7 free parts placed)"
    # the board that does not fit is a row and a P0 failure with T2 = 0: counted, not skipped
    assert (a["n"], a["P0_fails"], a["T0_fails"], a["mean_T2"]) == (2, 1, 1, 0.5)
    assert a["placer_failed"] == ["nofit"] and a["skipped_no_free_part"] == ["empty"]
    key = json.loads((out / "meta.json").read_text())["key"]
    assert key["source"] == "grid" and key["grid"] == grid_pack.PARAMS and key["cmd"] is None
    rows = {r["board"]: r for r in place_suite.read_rows(out / "rows.jsonl")}
    assert rows["fits"]["placer"]["status"] == "ok" and rows["fits"]["sha256"]["placed"]
    assert rows["nofit"]["P0_ok"] is False and rows["nofit"]["sha256"]["placed"] is None
