"""pcb-bcw0 step 6: dangling-stub cleaner (opt-in --dangling-clean)."""
from pathlib import Path

from router.fr_keepout import __main__ as m
from router.fr_keepout import dangling


def test_off_by_default():
    assert m.DANGLING_CLEAN is False


def test_routes_unchanged_when_off(monkeypatch):
    called = []
    monkeypatch.setattr(m, "_route", lambda inp, out, b, s=0: {"x": b})
    monkeypatch.setattr(m, "_dangling", lambda *a: called.append(1))
    assert m.route("i", "o", 100.0) == {"x": 100.0}
    assert not called


def test_on_reserves_time_and_cleans(monkeypatch):
    seen = {}
    monkeypatch.setattr(m, "DANGLING_CLEAN", True)
    monkeypatch.setattr(m, "_route", lambda inp, out, b, s=0: seen.setdefault("b", b) and {})
    monkeypatch.setattr(m, "_dangling", lambda info, *a: {**info, "dangling": "ran"})
    assert m.route("i", "o", 100.0)["dangling"] == "ran"
    assert seen["b"] == 100.0 - m.DANGLING_RESERVE_S


def test_clean_stops_at_deadline(tmp_path, monkeypatch):
    f = tmp_path / "o.kicad_pcb"
    f.write_text("(kicad_pcb)")
    monkeypatch.setattr(dangling.geom, "copper", lambda t: [])
    monkeypatch.setattr(dangling.sexpr, "parse_file", lambda p: [])
    info = dangling.clean(f, f, f, deadline=0.0, clock=lambda: 1.0)
    assert info["by_deadline"] and info["rounds"] == 0 and info["deleted"] == 0


def test_clean_deletes_only_routed(tmp_path, monkeypatch):
    f = Path(tmp_path / "o.kicad_pcb")
    f.write_text("x")
    items = {"in": 1, "own": 2}
    monkeypatch.setattr(dangling.geom, "copper", lambda t: [("in",)] if t == "INP" else [])
    monkeypatch.setattr(dangling.geom, "uuid_of", lambda c: c[0])
    rounds = iter([{"in", "own"}, set()])
    monkeypatch.setattr(dangling.drc, "_is_excluded", lambda v: False)

    def fake_run(*a, **k):
        names = next(rounds)
        return {"report": {"violations": [{"type": "track_dangling", "items": [{"uuid": n} for n in names]}]}}
    tree = [("own",), ("in",)]
    monkeypatch.setattr(dangling.drc, "run", fake_run)
    monkeypatch.setattr(dangling.sexpr, "parse_file", lambda p: "INP" if p == f.with_name("i") else tree)
    monkeypatch.setattr(dangling.sexpr, "head", lambda c: "segment")
    monkeypatch.setattr(dangling.geom, "COPPER_KINDS", {"segment"})
    monkeypatch.setattr(dangling.metrics, "_write", lambda t, p: None)
    info = dangling.clean(f, f, f.with_name("i"), deadline=1e9, clock=lambda: 0.0)
    assert info["deleted"] == 1 and info["left"] == 0 and tree == [("in",)]
