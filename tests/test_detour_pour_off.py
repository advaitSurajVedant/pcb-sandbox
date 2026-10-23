"""pcb-r0xj: v40's argv takes the unchanged path (--detour-pour off); the switch only flips detour.ENABLED."""
from router import fr_keepout  # noqa: F401
from router.fr_keepout import __main__ as m
from router.fr_keepout import detour


def test_off_calls_route_all_unchanged(monkeypatch):
    seen = []
    monkeypatch.setattr(m, "_route_all", lambda inp, out, b, s=0: seen.append((inp, out, b, s)) or {"ok": 1})
    monkeypatch.setattr(detour, "make_plan", lambda *a, **k: (_ for _ in ()).throw(AssertionError("planned while off")))
    monkeypatch.setattr(detour, "ENABLED", False)
    assert m.route("i", "o", 100.0, 3) == {"ok": 1}
    assert seen == [("i", "o", 100.0, 3)]


def test_on_without_items_routes_original_input(monkeypatch, tmp_path):
    seen = []
    monkeypatch.setattr(m, "_route_all", lambda inp, out, b, s=0: seen.append(inp) or {})
    monkeypatch.setattr(detour, "make_plan", lambda inp, work: (inp, []))
    monkeypatch.setattr(detour, "ENABLED", True)
    m.route("i", str(tmp_path / "o.kicad_pcb"), 100.0, 0)
    assert seen == ["i"]
