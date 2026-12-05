"""E571: hole inflation keeps max(board rule, pad's own clearance) from a slot's edge."""
import importlib.util
import sys
from pathlib import Path

R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
from router.learn.viaspot import hole_clear as H  # noqa: E402

spec = importlib.util.spec_from_file_location("autopsy", R / "tools/autopsy.py")
A = importlib.util.module_from_spec(spec)
sys.modules["autopsy"] = A
spec.loader.exec_module(A)

TXT = """(kicad_pcb (footprint "X" (at 10 20 0)
 (pad "" np_thru_hole oval (at 0 0 90) (size 4 10) (drill oval 4 10) (layers "*.Cu") (clearance 4.25))
 (pad "1" thru_hole circle (at 5 0) (size 1.6 1.6) (drill 0.8) (layers "*.Cu"))))"""


def test_holes_use_larger_clearance():
    hs = H.holes(A, TXT, 0.25)
    assert len(hs) == 2
    slot, rnd = hs
    assert slot[5] == 4.25 and rnd[5] == 0.25
    assert slot[2] == 10 and slot[3] == 4 and slot[4] % 180 == 0
    assert abs(rnd[0] - 15) < 1e-6


def test_paint_blocks_within_clearance():
    class Gr:
        nl = 1
        calls = []

        def __init__(s):
            s.full = ["f"]
            s.vfull = "v"

        def _capsule(s, grids, k, xa, ya, xb, yb, r):
            s.calls.append(("c", r))

        def _disk(s, grids, k, x, y, r):
            s.calls.append(("d", r))

    g = Gr()
    H.paint(g, H.holes(A, TXT, 0.25), 1.0, 0.6, {})
    rs = sorted(r for _, r in g.calls)
    assert abs(max(rs) - 6.75) < 1e-6   # slot wire grid 2 + 4.25 + 0.5; via grid 6.55
    assert any(abs(r - 6.75) < 1e-6 for r in rs)
