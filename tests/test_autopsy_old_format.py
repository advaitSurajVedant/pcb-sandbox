"""tools/autopsy.py parse_board on old KiCad 4/5 boards whose copper layers are renamed ("Front", "Top", "GND"):
their wires, vias and pads are read (RFC 2026-11-12-autopsy-old-format-designer-wire)."""
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)

P8000 = ROOT / "runs/fixtures/P8000_WDC_Emulator_P8000_WDC_Emulator/raw.kicad_pcb"

OLD = """(kicad_pcb (version 4) (host pcbnew 4.0.7)
  (layers
    (0 Front signal)
    (1 GND power)
    (31 Back signal)
    (44 Edge.Cuts user)
  )
  (net 0 "")
  (net 1 //ASTB)
  (module R (layer Front) (at 10 10)
    (pad 1 smd rect (at 0 0) (size 1 1) (layers Front F.Paste F.Mask) (net 1 //ASTB))
    (pad 2 thru_hole circle (at 2 0) (size 1 1) (drill 0.5) (layers *.Cu *.Mask) (net 1 //ASTB))
  )
  (segment (start 10 10) (end 20 10) (width 0.2) (layer Front) (net 1))
  (segment (start 20 10) (end 20 15) (width 0.2) (layer Back) (net 1))
  (via (at 20 10) (size 0.6) (drill 0.3) (layers Front Back) (net 1))
)
"""


def test_renamed_copper_layers_are_read():
    b = A.parse_board(None, text=OLD)
    assert b["layers"] == ["F.Cu", "In1.Cu", "B.Cu"]
    assert b["nets"][1] == "//ASTB"
    assert [(t[5], b["nets"][t[6]]) for t in b["tracks"]] == [(0, "//ASTB"), (2, "//ASTB")]
    assert b["stats"]["length_mm"] == 15.0
    assert b["vias"][0][5] == 0b111   # Front to Back: every copper layer
    assert [p[6] for p in b["pads"]] == [0b001, 0b111]


def test_p8000_designer_copper():
    if not P8000.exists():
        pytest.skip("P8000 designer board not present")
    b = A.parse_board(P8000)
    assert b["layers"] == ["F.Cu", "B.Cu"]
    assert len(b["tracks"]) == 1503 and b["stats"]["length_mm"] == 9162.2
    assert len(b["vias"]) == 27 and all(v[5] for v in b["vias"])
    assert len(b["pads"]) == 500
