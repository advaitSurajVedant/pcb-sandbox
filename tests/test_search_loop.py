import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from router.search import loop  # noqa: E402


def test_rip_sets_empty_when_nothing_unconnected():
    from eval import sexpr
    tree = sexpr.parse("(kicad_pcb (version 1))")
    assert loop.rip_sets({"tree": tree, "report": {}}) == []


def test_budget_constants_leave_room():
    assert loop.MOVE_MIN_S >= 60.0 + 30.0 - 1  # reroute.MIN_S + a 30 s Freerouting job
    assert loop.MARGIN_S > 0
