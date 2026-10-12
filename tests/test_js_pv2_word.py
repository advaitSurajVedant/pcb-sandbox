import sys

sys.path.insert(0, "scripts")
from js_pv2_common import word  # noqa: E402


def row(b, c, s0, fin):
    return {"board": b, "connections": c, "s0": s0, "fin": fin}


def test_no_close():
    assert word([row("a", 50, 3, 3), row("b", 50, 2, None)])[0] == "NO-CLOSE"


def test_closes_small():
    w, comp, reach = word([row("a", 100, 3, 2), row("b", 100, 1, 1)])
    assert w == "CLOSES-SMALL" and comp == 0 and reach < .005


def test_closes_by_completed_and_reach():
    assert word([row("a", 100, 1, 0), row("b", 100, 1, 0)])[0] == "CLOSES"
    # Das does not count as completed, but its reach counts: 16 of 40 closes -> .0114
    assert word([row("LED", 40, 16, 0)])[0] == "CLOSES"
    assert word([row("DasBlinkinput_x", 72, 2, 0)])[0] == "CLOSES-SMALL"
