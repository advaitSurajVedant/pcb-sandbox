import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from pool_v2_route import classify  # noqa: E402


def test_classes():
    ok = {"P0_ok": True, "router": "ok", "T2": 1.0, "clean": True}
    assert classify(None) == "NOT RUN"
    assert classify({"error": "x"}) == "FAILED"
    assert classify({**ok, "P0_ok": False}) == "FAILED"
    assert classify({**ok, "router": "timeout"}) == "FAILED"
    assert classify(ok) == "CLEAN"
    assert classify({**ok, "clean": False, "T2": 0.9}) == "OPEN"
    assert classify({**ok, "clean": False}) == "COMPLETE NOT CLEAN"


def test_grid_classes():
    ok = {"P0_ok": True, "router": "ok", "T2": 1.0, "clean": True}
    assert classify(None, "no fit: x") == "NO PLACEMENT"
    assert classify(ok, "timeout") == "NO PLACEMENT"
    assert classify({**ok, "P0_ok": False}, "ok") == "P0 FAIL"
    assert classify({**ok, "P0_ok": False, "error": "e"}, "ok") == "FAILED"
    assert classify(ok, "ok") == "CLEAN"
    assert classify(None, "ok") == "NOT RUN"


def test_moved():
    from pool_v2_route import aa_moved, grid_moved, band
    assert band(.9, .8) == (.8, .9)
    assert aa_moved("OPEN", "CLEAN", .9, 1.0)
    assert aa_moved("OPEN", "OPEN", .90, .93)
    assert not aa_moved("OPEN", "OPEN", .90, .91)
    assert grid_moved("NO PLACEMENT", None, "OPEN", "OPEN", .9, .9) == (False, "")
    assert grid_moved("OPEN", .80, "OPEN", "OPEN", .9, .92) == (True, "worse")
    assert grid_moved("OPEN", .95, "OPEN", "OPEN", .9, .92) == (True, "better")
    assert grid_moved("OPEN", .91, "OPEN", "OPEN", .9, .92) == (False, "")
    assert grid_moved("OPEN", .9, "CLEAN", "COMPLETE NOT CLEAN", .9, .9)[0]
