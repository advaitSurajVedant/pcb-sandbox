"""pcb-vfti: --reroute-early switch (default off) of the fr_keepout reroute stage (fr-keepout-v32)."""
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router.fr_keepout import reroute  # noqa: E402


def _stub(monkeypatch):
    monkeypatch.setattr(reroute, "_score", lambda *a, **k: (0, 20, 0))
    monkeypatch.setattr(reroute.sexpr, "parse_file", lambda p: [])
    monkeypatch.setattr(reroute.keepout, "board_minima", lambda p: dict())
    monkeypatch.setattr(reroute.keepout, "netless_items", lambda t: [])


def test_default_off():
    assert reroute.EARLY_AT_S == 0.0
    assert reroute.EARLY_OPEN == 8
    assert '"--reroute-early"' in (ROOT / "router/fr_keepout/__main__.py").read_text()


def test_off_no_early_key(monkeypatch, tmp_path):
    _stub(monkeypatch)
    r = reroute.reroute(tmp_path / "o", tmp_path / "b", tmp_path / "i", tmp_path / "i", tmp_path, [], 100.0, rounds=0)
    assert "early" not in r and r["remaining_s"] == 100.0


def test_on_caps(monkeypatch, tmp_path):
    _stub(monkeypatch)
    monkeypatch.setattr(reroute, "EARLY_AT_S", 165.0)
    monkeypatch.setattr(reroute, "EARLY_T0", time.monotonic() - 40)
    r = reroute.reroute(tmp_path / "o", tmp_path / "b", tmp_path / "i", tmp_path / "i", tmp_path, [], 230.0, rounds=0)
    assert r["early"]["fired"] is True and 124 < r["remaining_s"] < 126
