"""E252: own-finisher hook in router/fr_keepout/__main__.py (finisher itself mocked; real run is the PSLab check)."""
from router.finish import own_finisher as of
from router.fr_keepout import __main__ as M


def _fake(monkeypatch, opens, res):
    monkeypatch.setattr(of, "_opens", lambda o, i: opens)
    monkeypatch.setattr(of, "finish", lambda *a, **k: dict(res))


def test_flag(monkeypatch):
    monkeypatch.delenv("PCB_OWN_FINISHER", raising=False)
    assert not of.enabled()
    monkeypatch.setenv("PCB_OWN_FINISHER", "1")
    assert of.enabled()


def test_clean_board_untouched(tmp_path, monkeypatch):
    out = tmp_path / "o.kicad_pcb"
    out.write_text("A")
    _fake(monkeypatch, [], {})
    assert M._own_finish(out, out, 100)["skipped"] == "no opens"
    assert out.read_text() == "A"


def test_laid_open_applied(tmp_path, monkeypatch):
    out = tmp_path / "o.kicad_pcb"
    out.write_text("A")
    fin = tmp_path / "f.kicad_pcb"
    fin.write_text("B")
    _fake(monkeypatch, [{"x": 1}], dict(final=str(fin), new_shorts=0, new_drc=0, opens_before=5, opens_after=3))
    assert M._own_finish(out, out, 100)["applied"] and out.read_text() == "B"


def test_drc_error_wire_not_applied(tmp_path, monkeypatch):
    out = tmp_path / "o.kicad_pcb"
    out.write_text("A")
    fin = tmp_path / "f.kicad_pcb"
    fin.write_text("B")
    _fake(monkeypatch, [{"x": 1}], dict(final=str(fin), new_shorts=0, new_drc=1, opens_before=5, opens_after=3))
    assert not M._own_finish(out, out, 100)["applied"] and out.read_text() == "A"
