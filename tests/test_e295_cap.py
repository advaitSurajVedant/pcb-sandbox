import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from router.fr_keepout import lane_ribbon  # noqa: E402


def _dsn(n):
    nets = "".join("    (net N%d\n      (pins U1-%d U2-%d)\n    )\n" % (i, i, i) for i in range(n))
    return ("(pcb x\n  (library\n  )\n  (placement\n  )\n  (network\n" + nets +
            "    (class c N0\n    )\n  )\n  (wiring\n  )\n)\n")


def _lanes(n):
    return [dict(net="N%d" % i, group="g", w=0.2, clr=0.2, layer="F.Cu", near="U1-%d" % i, far="U2-%d" % i,
                 pts=[(0.0, i * 0.5), (7.3, i * 0.5)]) for i in range(n)]


def _run(cap):
    lane_ribbon.CAP = cap
    lane_ribbon.APPLIED.clear(); lane_ribbon.SKIPPED.clear()
    lane_ribbon.apply(_dsn(18), _lanes(18))
    return len(lane_ribbon.APPLIED)


def test_cap_keeps_all_lanes():
    try:
        assert _run(False) < 18
        assert _run(True) == 18
    finally:
        lane_ribbon.CAP = False
