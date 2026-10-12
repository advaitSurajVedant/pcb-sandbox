import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import pv2_legal_human as m


def test_kept_boundaries():
    assert m.kept(10, 10, 70) == 0.0          # equal: nothing kept
    assert m.kept(10, 12, 70) == 0.0          # legal form is worse than the search: clipped at 0
    assert abs(m.kept(10, 3, 70) - 7 / 70 / 35) < 1e-12
    assert m.kept(10, None, 70) == 0.0        # no legal form
    assert m.kept(10, 0, 0) == 0.0            # no connections


def test_word_boundaries():
    assert m.word([0.0] * 6, False, False)[0] == "NOT-REACHABLE"
    assert m.word([0.0062] * 1 + [0.0] * 5, False, False)[0] == "REACHABLE"        # K = .0100
    assert m.word([0.0061] + [0.0] * 5, False, False)[0] == "NOT-REACHABLE"        # K = .0099
    assert m.word([0.0] * 6, True, False)[0] == "NOT-REACHABLE"                    # one clean2 is not both
    assert m.word([0.0] * 6, True, True)[0] == "REACHABLE"


def test_mean_open():
    assert m.mean_open([2, 4]) == 3
    assert m.mean_open([None, 4]) == 4
    assert m.mean_open([]) is None
