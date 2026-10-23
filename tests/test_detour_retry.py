"""pcb-w016: --detour-retry. Off = v40; clean first route = no plan call, output untouched."""
from router import fr_keepout  # noqa: F401
from router.fr_keepout import __main__ as m
from router.fr_keepout import detour, pour


def _boom(*a, **k):
    raise AssertionError("planned")


def test_off_is_v40(monkeypatch):
    monkeypatch.setattr(detour, "RETRY", False)
    monkeypatch.setattr(detour, "ENABLED", False)
    monkeypatch.setattr(m, "_route_all", lambda inp, out, b, s=0: {"ok": 1})
    monkeypatch.setattr(detour, "make_plan", _boom)
    assert m.route("i", "o", 100.0, 3) == {"ok": 1}


def test_clean_first_route_no_plan(monkeypatch, tmp_path, capsys):
    out = tmp_path / "o.kicad_pcb"
    out.write_text("first")
    monkeypatch.setattr(detour, "RETRY", True)
    monkeypatch.setattr(m, "_route_all", lambda inp, o, b, s=0: {"ok": 1})
    monkeypatch.setattr(pour, "_score", lambda p, r: ([], 0, 0))
    monkeypatch.setattr(detour, "make_plan", _boom)
    info = m.route(str(tmp_path / "i.kicad_pcb"), str(out), 600.0, 0)
    assert info["ok"] == 1 and out.read_text() == "first"
    assert "skipped clean" in capsys.readouterr().err


def test_no_planned_open_net(monkeypatch, tmp_path, capsys):
    out = tmp_path / "o.kicad_pcb"
    out.write_text("first")
    monkeypatch.setattr(detour, "RETRY", True)
    monkeypatch.setattr(m, "_route_all", lambda inp, o, b, s=0: {})
    monkeypatch.setattr(pour, "_score", lambda p, r: (["N1"], 0, 0))
    monkeypatch.setattr(detour, "make_plan", lambda inp, w: (inp, [{"net": "X"}]))
    m.route(str(tmp_path / "i.kicad_pcb"), str(out), 600.0, 0)
    assert out.read_text() == "first" and "no planned open net" in capsys.readouterr().err
