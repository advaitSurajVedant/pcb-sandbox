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
