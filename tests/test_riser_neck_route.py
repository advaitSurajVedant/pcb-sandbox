import importlib.util
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("rnr", ROOT / "scripts" / "riser_neck_route.py")
rnr = importlib.util.module_from_spec(spec)
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
sys.modules["rnr"] = rnr
spec.loader.exec_module(rnr)

SRC = ROOT / "runs/eval/joint-search-v2-place-v2-e7-r1/place-v2/newer-motor-controllers_stm32f407riser/placed.kicad_pcb"


def _fp(n_pads=64, extra=""):
    pads = "".join(f'\t(pad "{i}" smd rect (at 0 0) (size 0.3 1.8) (layers "F.Cu"))\n' for i in range(n_pads))
    return f'(kicad_pcb\n(footprint "{rnr.LIB}"\n{pads}{extra})\n(footprint "X"\n(pad "1" smd rect (size 0.3 1.8))\n)\n)\n'


def test_narrow_restore_synthetic():
    s = _fp(extra='(pad "99" smd rect (at 0 0) (size 1.8 0.3))\n')
    s = s.replace('"99"', '"99"')
    with pytest.raises(AssertionError):
        rnr.narrow(s)  # 65 pads at 0.3: not exactly 64
    s = _fp()
    t = rnr.narrow(s)
    assert t.count("(size 0.29 1.8)") == 64 and t.count("(size 0.3 1.8)") == 1  # the other footprint is untouched
    assert rnr.restore(t) == s


@pytest.mark.skipif(not SRC.exists(), reason="stored board absent")
def test_roundtrip_stored_board():
    s = SRC.read_text()
    t = rnr.narrow(s)
    assert t != s and rnr.restore(t) == s
    assert sum(1 for a, b in zip(s.splitlines(), t.splitlines()) if a != b) == 64


def test_args_tag_seed():
    assert rnr._args([]) == (None, 0)
    assert rnr._args(["--tag", "r2", "--seed", "1"]) == ("r2", 1)
    with pytest.raises(SystemExit):
        rnr._args(["--bogus"])


def test_seg_lengths(tmp_path):
    b = tmp_path / "b.kicad_pcb"
    b.write_text("(segment (start 0 0) (end 3 4) (width 0.5) (layer F.Cu))\n"
                 "(segment (start 0 0) (end 0 2) (width 0.2898) (layer F.Cu))\n")
    assert rnr.seg_lengths(b) == {"0.2898": 2.0, "0.5": 5.0}
