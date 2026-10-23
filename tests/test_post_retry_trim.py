"""pcb-vmu9 (v46): a post-retry try runs the overhang trim only when --dangling-trim-overhang is on."""
from router.fr_keepout import __main__ as m
from router.fr_keepout import dangling, fallback, trim

TRIMMED = {"found": 1, "trimmed": 1, "opens_before": 0, "opens_after": 0}


def _run(tmp_path, monkeypatch, trim_on):
    work = tmp_path / "fr-work"
    work.mkdir()
    (work / "pre_fallback.kicad_pcb").write_text("x")
    (work / "input.kicad_pcb").write_text("r")
    out = tmp_path / "routed.kicad_pcb"
    out.write_text("o")
    calls = []
    scores = iter([(0, 1, 0), (0, 0, 0)])
    monkeypatch.setattr(m.reroute, "_score", lambda *a: next(scores))
    monkeypatch.setattr(fallback, "fallback", lambda *a, **k: calls.append("fb"))
    monkeypatch.setattr(dangling, "clean", lambda *a, **k: calls.append("dang"))
    monkeypatch.setattr(trim, "trim_overhang", lambda *a, **k: calls.append("trim") or TRIMMED)
    monkeypatch.setattr(m, "POST_RETRIES", 1)
    monkeypatch.setattr(m, "DANGLING_TRIM", trim_on)
    info = m._post_retry({"fallback_s": 1.0}, out, m.time.monotonic(), 600.0)
    return calls, info


def test_trim_in_try_only_when_on(tmp_path, monkeypatch):
    calls, info = _run(tmp_path, monkeypatch, True)
    assert calls == ["fb", "dang", "trim"]
    assert info["post_retry"][1]["trim"]["trimmed"] == 1


def test_no_trim_when_off(tmp_path, monkeypatch):
    calls, info = _run(tmp_path, monkeypatch, False)
    assert calls == ["fb", "dang"]
    assert "trim" not in info["post_retry"][1]
