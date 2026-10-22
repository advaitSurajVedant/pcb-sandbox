"""pcb-s3wl (v38): opt-in power pour (--power-pour)."""
from router.fr_keepout import __main__ as m
from router.fr_keepout import pour


def test_off_by_default_and_never_called(monkeypatch):
    assert pour.ENABLED is False
    called = []
    monkeypatch.setattr(m, "_route", lambda inp, out, b, s=0: {"x": b})
    monkeypatch.setattr(pour, "power_pour", lambda *a, **k: called.append(1))
    assert m.route("i", "o", 100.0) == {"x": 100.0}
    assert not called


def test_on_reserves_time_and_runs(monkeypatch, tmp_path):
    seen = {}
    out = tmp_path / "o.kicad_pcb"
    out.write_text("x")
    monkeypatch.setattr(pour, "ENABLED", True)
    monkeypatch.setattr(m, "_route", lambda inp, o, b, s=0: seen.setdefault("b", b) and {})
    monkeypatch.setattr(pour, "power_pour", lambda *a, **k: {"kept": ["GND@B.Cu"]})
    info = m.route(tmp_path / "i.kicad_pcb", out, 100.0)
    assert info["pour"] == {"kept": ["GND@B.Cu"]}
    assert seen["b"] == 100.0 - pour.RESERVE_S


def test_accept_needs_closed_open_no_new_error_no_short():
    b = (["GND", "GND"], 0, 0)
    assert pour.accept(b, (["GND"], 0, 0))
    assert not pour.accept(b, (["GND", "GND"], 0, 0))      # closes nothing
    assert not pour.accept(b, (["GND"], 1, 0))             # new error
    assert not pour.accept(b, (["GND"], 0, 1))             # new short


def test_open_nets_unique_in_order():
    assert pour.open_nets(["B", "A", "B", ""]) == ["B", "A"]


def test_tries_layers_and_keeps_first_that_closes(monkeypatch, tmp_path):
    out = tmp_path / "o.kicad_pcb"
    inp = tmp_path / "i.kicad_pcb"
    out.write_text("x")
    inp.write_text("x")
    scores = iter([(["GND"], 0, 0), (["GND"], 0, 0), ([], 0, 0)])  # base, F.Cu fails, B.Cu closes
    monkeypatch.setattr(pour, "_score", lambda *a: next(scores))
    monkeypatch.setattr(pour, "_pcbnew", lambda args: {"order": ["F.Cu", "B.Cu"]} if args[0] == "layers"
                        else (tmp_path / "o-pour.kicad_pcb").write_text("z") and {})
    monkeypatch.setattr(pour.kicad_py, "run", lambda *a, **k: None)
    info = pour.power_pour(out, inp, 1e9, clock=lambda: 0.0)
    assert info["kept"] == ["GND@B.Cu"] and info["tried"] == 2 and info["after"] == 0
    assert out.read_text() == "z"


def test_stops_at_deadline(monkeypatch, tmp_path):
    out = tmp_path / "o.kicad_pcb"
    out.write_text("x")
    monkeypatch.setattr(pour, "_score", lambda *a: (["GND"], 0, 0))
    monkeypatch.setattr(pour, "_pcbnew", lambda args: {"order": ["F.Cu"]})
    info = pour.power_pour(out, out, 0.0, clock=lambda: 1.0)
    assert info["timeout"] and info["tried"] == 0 and out.read_text() == "x"


def test_after_flag_full_budget_then_pour_and_skip(monkeypatch, tmp_path):
    seen = {}
    out = tmp_path / "o.kicad_pcb"
    out.write_text("x")
    monkeypatch.setattr(m, "POUR_AFTER", True)
    monkeypatch.setattr(m, "_route", lambda inp, o, b, s=0: seen.setdefault("b", b) and {})
    monkeypatch.setattr(pour, "power_pour", lambda *a, **k: {"kept": []})
    info = m.route(tmp_path / "i.kicad_pcb", out, 100.0)
    assert seen["b"] == 100.0 and info["pour"] == {"kept": []}
    info = m.route(tmp_path / "i.kicad_pcb", out, 5.0)  # nothing left: skipped, board untouched
    assert info["pour"]["skipped"] == "time" and out.read_text() == "x"


def test_after_flag_pour_keeping_nothing_leaves_board_bytes(monkeypatch, tmp_path):
    out = tmp_path / "o.kicad_pcb"
    out.write_text("board-bytes")
    monkeypatch.setattr(m, "POUR_AFTER", True)
    monkeypatch.setattr(m, "_route", lambda inp, o, b, s=0: {})
    monkeypatch.setattr(pour, "_score", lambda *a: (["GND"], 0, 0))
    monkeypatch.setattr(pour, "_pcbnew", lambda args: {"order": []})
    m.route(tmp_path / "i.kicad_pcb", out, 100.0)
    assert out.read_text() == "board-bytes"
