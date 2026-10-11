"""pcb-ypc4: the reading function of scripts/pool_ref_route.py on made-up rows."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import pool_ref_route as p  # noqa: E402


def run(open_, router="ok", t0=True, t1=0, error=False):
    return {"router": router, "open": open_, "t0_ok": t0, "t1": t1, "error": error}


def test_not_run():
    assert p.full_reading([], 3, 3) == "NOT RUN"


def test_error_never_counts_as_open_or_complete():
    assert p.full_reading([run(0, router="timeout")], 3, 3) == "ERROR"
    assert p.full_reading([run(None, error=True)], 3, 3) == "ERROR"
    assert p.full_reading([run(5), run(0, router="crash")], 3, 3) == "ERROR"


def test_router_bound_every_run_open():
    assert p.full_reading([run(2)], 0, 0) == "ROUTER-BOUND"
    assert p.full_reading([run(2), run(7)], 0, 0) == "ROUTER-BOUND"


def test_placement_bound_needs_v4_open_in_both():
    assert p.full_reading([run(0), run(0)], 1, 4) == "PLACEMENT-BOUND"
    assert p.full_reading([run(0)], 0, 4) == "MIXED"
    assert p.full_reading([run(0)], 1, 0) == "MIXED"


def test_mixed():
    assert p.full_reading([run(0), run(3)], 2, 2) == "MIXED"
    assert p.full_reading([run(0, t0=False)], 2, 2) == "MIXED"  # complete but a T0 flag
    assert p.full_reading([run(0, t1=1)], 2, 2) == "MIXED"


def test_ref_vs_v4():
    assert p.ref_vs_v4([4], 2, 3) == "more"
    assert p.ref_vs_v4([2, 9], 2, 3) == "equal"
    assert p.ref_vs_v4([1], 2, 3) == "fewer"
