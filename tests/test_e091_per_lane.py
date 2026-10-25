"""E091: with PER_LANE a ribbon with one failed lane keeps its other lanes; off, the whole ribbon is dropped."""
import pytest

pytest.importorskip("pcbnew")
from router.bundle_core import core  # noqa: E402


def _case():
    rb = [{"conns": [1, 2, 3]}]
    lanes = [{"conn": c, "net": "n", "layer": "F.Cu", "poly": [], "width": 0.2} for c in (1, 2)]
    return rb, lanes


def test_whole_drops_ribbon(monkeypatch):
    monkeypatch.setattr(core, "PER_LANE", False)
    rb, lanes = _case()
    assert core.whole_bundles(rb, lanes, {}) == []


def test_per_lane_keeps_mates(monkeypatch):
    monkeypatch.setattr(core, "PER_LANE", True)
    rb, lanes = _case()
    assert {ln["conn"] for ln in core.whole_bundles(rb, lanes, {})} == {1, 2}
