"""The grid-packing baseline (eval/grid_pack.py) and its source in eval/place_suite.py. e6 draft. pcbnew and
kicad-cli run for real on the P0 fixture board; no routing."""
from __future__ import annotations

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
