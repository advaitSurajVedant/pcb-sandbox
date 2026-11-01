import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from router.fr_keepout import lane_ribbon  # noqa: E402
from tests.test_e295_cap import _dsn, _lanes  # noqa: E402


def _gap(tight):
    lane_ribbon.TIGHT = tight
    lane_ribbon.CAP = True
    lane_ribbon.APPLIED.clear(); lane_ribbon.SKIPPED.clear()
    ls = _lanes(2)
    ls[0]["pts"] = [(0.0, 0.0), (30.0, 0.0)]
    ls[1]["pts"] = [(0.0, 3.0), (30.0, 3.0)]
    out = lane_ribbon.apply(_dsn(2), ls)
    ln = lane_ribbon.APPLIED[0]
    m = re.search(r"\(wire \(path F\.Cu \d+\s+([-\d.]+) ", out)
    return ln["c"] - ln["a"], m is not None


def test_tight_gap_is_one_wire_plus_clearance():
    try:
        wide, _ = _gap(False)
        tight, ok = _gap(True)
        assert ok
        assert wide >= 1.5
        assert abs(tight - (0.2 + 0.2 + lane_ribbon.GAPX)) < 1e-6
    finally:
        lane_ribbon.TIGHT = False
        lane_ribbon.CAP = False
