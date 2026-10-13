import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
from measure_escape_width import blocked, classify, gap  # noqa: E402


def test_gap_rule_one_pair():
    # pad pitch 0.5 mm, neighbour 0.3 mm wide: gap at 0.5 track = 0.5-0.15-0.25 = 0.10
    assert abs(gap(0.5, 0.3, 0.5) - 0.10) < 1e-9
    assert blocked(0.5, 0.3, 0.5, 0.2)          # 0.10 < 0.2
    assert not blocked(0.5, 0.3, 0.2, 0.15)     # gap 0.25 >= 0.15


def test_pth_end_reading():
    from measure_escape_width import parse_end
    d = "PTH pad 3 [Net-(C1-Pad2)] of IC1"
    assert parse_end(d, "L") is None                       # reading L: OTHER-END
    assert parse_end(d, "P") == ("3", "Net-(C1-Pad2)", "IC1")
    assert parse_end("Pad 1 [GND] of R12 on F.Cu", "L") == ("1", "GND", "R12")
    assert parse_end("Track [GND] on B.Cu, length 0.6 mm", "P") is None


def test_classify():
    e = {"d": 0.5, "m_nb": 0.3, "c": 0.2}
    free = {"d": None, "m_nb": 0.0, "c": 0.2}
    assert classify(0.5, 0.2, [e, free]) == "ESCAPE"
    assert classify(0.2, 0.2, [e, free]) == "NOT-ESCAPE"   # no room gained
    assert classify(0.5, 0.2, [e, None]) == "OTHER-END"
    assert classify(0.5, 0.2, [free, free]) == "NOT-ESCAPE"
