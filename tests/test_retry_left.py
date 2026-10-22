"""pcb-n5fn (v40): opt-in whole-route retry in the time left (--retry-left)."""
from router.fr_keepout import __main__ as m
from router.fr_keepout import reroute


def _stub(monkeypatch, tmp_path, first, later):
    """_route_main writes 'A1' (then 'A2', ...) into the target; _score returns first, then later in order."""
    calls = {"n": 0}
    scores = {}

    def rm(inp, o, b, seed, t0):
        calls["n"] += 1
        o.write_text("A%d" % calls["n"])
        scores["A%d" % calls["n"]] = first if calls["n"] == 1 else later[calls["n"] - 2]
        return {}

    monkeypatch.setattr(m, "_route_main", rm)
    monkeypatch.setattr(m, "_via2", lambda *a, **k: None)
    monkeypatch.setattr(reroute, "_score", lambda path, rules, work=None: scores[path.read_text()])
    return calls


def test_flag_off_by_default():
    assert m.RETRY_LEFT is False


def test_clean_attempt_one_is_byte_equal_to_flag_off(monkeypatch, tmp_path):
    out = tmp_path / "o.kicad_pcb"
    _stub(monkeypatch, tmp_path, (0, 0, 3), [])
    m.route(tmp_path / "i", out, 100.0)
    off = out.read_text()
    monkeypatch.setattr(m, "RETRY_LEFT", True)
    calls = _stub(monkeypatch, tmp_path, (0, 0, 3), [])
    info = m.route(tmp_path / "i", out, 100.0)
    assert out.read_text() == off == "A1" and calls["n"] == 1 and info["retry"] == []


def test_worse_or_equal_retry_never_kept(monkeypatch, tmp_path):
    out = tmp_path / "o.kicad_pcb"
    monkeypatch.setattr(m, "RETRY_LEFT", True)
    calls = _stub(monkeypatch, tmp_path, (0, 1, 0), [(0, 2, 0), (0, 1, 0), (1, 0, 0)])
    info = m.route(tmp_path / "i", out, 100.0)
    assert out.read_text() == "A1" and calls["n"] >= 2
    assert all(not r["kept"] for r in info["retry"] if "kept" in r)


def test_better_retry_kept_and_stops_when_clean(monkeypatch, tmp_path):
    out = tmp_path / "o.kicad_pcb"
    monkeypatch.setattr(m, "RETRY_LEFT", True)
    calls = _stub(monkeypatch, tmp_path, (0, 2, 0), [(0, 1, 0), (0, 0, 0), (0, 0, 0)])
    info = m.route(tmp_path / "i", out, 100.0)
    assert out.read_text() == "A3" and calls["n"] == 3 and info["retry_final"] == [0, 0, 0]


def test_no_retry_without_time(monkeypatch, tmp_path):
    out = tmp_path / "o.kicad_pcb"
    monkeypatch.setattr(m, "RETRY_LEFT", True)
    calls = _stub(monkeypatch, tmp_path, (0, 2, 0), [(0, 0, 0)])
    info = m.route(tmp_path / "i", out, 10.0)
    assert calls["n"] == 1 and out.read_text() == "A1" and info["retry"][0]["skipped"] == "time"
