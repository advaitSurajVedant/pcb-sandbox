import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from router.fr_keepout import keepout  # noqa: E402

DSN = """(structure
    (keepout "" (polygon signal 0  1000 0  0 1000  -1000 0  0 -1000))
    (keepout "" (polygon F.Cu 0  1000 0  0 1000  -1000 0  0 -1000))
    (rule
      (width 200)
      (clearance 200)
    )
)"""


def test_grows_all_layer_convex_only():
    out, n = keepout.inflate_edge_keepouts(DSN, 0.5)
    assert n == 1
    assert "1300 0 0 1300 -1300 0 0 -1300" in out
    assert out.count("1000 0  0 1000") == 1  # F.Cu keepout untouched


def test_no_growth_when_clearance_covers_edge():
    assert keepout.inflate_edge_keepouts(DSN, 0.2) == (DSN, 0)
    assert keepout.inflate_edge_keepouts(DSN, 0.0) == (DSN, 0)


def test_concave_untouched():
    t = DSN.replace("1000 0  0 1000  -1000 0  0 -1000", "0 0  4000 0  1000 1000  0 4000")
    assert keepout.inflate_edge_keepouts(t, 0.5)[1] == 0
