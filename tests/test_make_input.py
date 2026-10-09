import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from router.place import make_input as mi  # noqa: E402

BOARD = Path.home() / "pcb-data/pcbench/1-Wire-Wing-pcb_1-Wire_Wing/unrouted.kicad_pcb"


def test_classify():
    assert mi.classify("U1", "Lib:SOIC", True, 8) == "locked in the original"
    assert mi.classify("J3", "Lib:X", False, 2) == "connector"
    assert mi.classify("R1", "Lib:USB_C", False, 2) == "connector"
    assert mi.classify("H1", "Lib:X", False, 1) == "mounting hole or fiducial"
    assert mi.classify("R2", "Lib:Fiducial_1mm", False, 1) == "mounting hole or fiducial"
    assert mi.classify("LOGO1", "Lib:Logo", False, 0) == "no pads"
    assert mi.classify("R1", "Lib:R_0603", False, 2) is None
    assert mi.classify("JP1", "Lib:SolderJumper", False, 2) is None


def test_natural_order():
    assert sorted(["R10", "R2", "C1"], key=mi.natural_key) == ["C1", "R2", "R10"]


def test_pack_rows_wraps_and_spaces():
    pos = mi.pack_rows([(10, 2), (10, 5), (10, 3)], 0, 0, 25, gap=1)
    assert pos[0] == (0, 0) and pos[1] == (11, 0) and pos[2] == (0, 6)


@pytest.mark.skipif(not BOARD.exists(), reason="dev pool not present")
def test_convert_end_to_end(tmp_path):
    s = mi.convert(BOARD, tmp_path)
    fx = json.loads((tmp_path / "fixed.json").read_text())
    assert s["free"] == len(fx["free"]) and s["fixed"] == len(fx["fixed"])
    assert all(f["reason"] for f in fx["fixed"])
    ref = mi._pcbnew("info", tmp_path / "reference.kicad_pcb")
    inp = mi._pcbnew("info", tmp_path / "input.kicad_pcb")
    r = {f["uuid"]: f for f in ref["footprints"]}
    i = {f["uuid"]: f for f in inp["footprints"]}
    assert r.keys() == i.keys()
    for u, f in i.items():  # side, pads, reference unchanged
        assert (f["flipped"], f["pads"], f["ref"]) == (r[u]["flipped"], r[u]["pads"], r[u]["ref"])
    assert inp["outline"] == ref["outline"]
