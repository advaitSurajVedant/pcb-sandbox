"""E524: the legalize-deletion trigger fires only at deletions >= T, only on the plain pass, only with the flag set."""
import importlib

fk = importlib.import_module("router.fr_keepout.__main__")


def test_fires_only_at_threshold():
    env = {"PCB_MARGIN_TRIGGER": "20"}
    assert not fk.margin_trigger_fires(19, False, env)
    assert fk.margin_trigger_fires(20, False, env)
    assert fk.margin_trigger_fires(147, False, env)


def test_off_without_flag_and_after_restart():
    assert not fk.margin_trigger_fires(500, False, {})
    assert not fk.margin_trigger_fires(500, True, {"PCB_MARGIN_TRIGGER": "20"})


def test_route_flag_off_is_plain(monkeypatch):
    monkeypatch.delenv("PCB_MARGIN_TRIGGER", raising=False)
    calls = []
    monkeypatch.setattr(fk, "_route_plain", lambda i, o, b, s=0: calls.append(b) or {"x": 1})
    assert fk.route("i", "o", 100.0, 0) == {"x": 1} and calls == [100.0]


def test_route_restart_uses_remaining_budget(monkeypatch):
    monkeypatch.setenv("PCB_MARGIN_TRIGGER", "20")
    for k in ("PCB_E506_MARGIN", "PCB_E506_PAD", "PCB_MARGIN_RESTARTED"):
        monkeypatch.delenv(k, raising=False)
    calls = []

    def fake(i, o, b, s=0):
        calls.append(b)
        if len(calls) == 1:
            fk._TRIG.update(deletions=41)
            raise fk.MarginRestart()
        return {}
    monkeypatch.setattr(fk, "_route_plain", fake)
    info = fk.route("i", "o", 1000.0, 0)
    t = info["margin_trigger"]
    assert t["fired"] and t["deletions"] == 41 and len(calls) == 2 and calls[1] <= 1000.0
    assert t["restart_finished_in_budget"] and t["remaining_s"] <= 1000.0
    import os
    assert os.environ["PCB_E506_PAD"] == "1"
    for k in ("PCB_E506_MARGIN", "PCB_E506_PAD", "PCB_MARGIN_RESTARTED"):
        monkeypatch.delenv(k, raising=False)
