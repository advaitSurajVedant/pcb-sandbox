import os
from router.fr_keepout import pour


def _which(monkeypatch, on):
    monkeypatch.setattr(pour, "power_pour_single", lambda *a: "single")
    monkeypatch.setattr(pour, "power_pour_batched", lambda *a: "batched")
    if on:
        monkeypatch.setenv("E222_ON", "1")
    else:
        monkeypatch.delenv("E222_ON", raising=False)
    return pour.power_pour(None, None, 0.0)


def test_default_is_old_path(monkeypatch):
    assert _which(monkeypatch, False) == "single"


def test_flag_selects_batched(monkeypatch):
    assert _which(monkeypatch, True) == "batched"
