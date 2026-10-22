"""pcb-48oi: with --via-price-second ON, a board over 120 pads runs v37's path unchanged (no second pass)."""
from router.fr_keepout import __main__ as m
from router.fr_keepout import reroute, regions


def test_large_board_untouched(monkeypatch, tmp_path):
    out = tmp_path / "o.kicad_pcb"
    calls = []

    def rm(inp, o, b, seed, t0):
        calls.append(b)
        o.write_text("A1")
        return {}

    monkeypatch.setattr(m, "_route_main", rm)
    monkeypatch.setattr(m, "VIA2_COST", 1000)
    monkeypatch.setattr(regions, "pad_dump", lambda inp: {"pads": 121})
    monkeypatch.setattr(reroute, "_score", lambda *a, **k: (0, 0, 0))
    info = m.route(tmp_path / "i", out, 300.0)
    assert out.read_text() == "A1" and len(calls) == 1
    assert info["via2"]["skipped"] == "pads>120"
    assert not any("via_costs" in x for x in reroute.EXTRA_FR_ARGS)
