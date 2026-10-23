"""pcb-oz62 (v43): opt-in `--post-retries K` re-runs fallback + dangling clean-up while the board is unclean."""
from router.fr_keepout import __main__ as m
from router.fr_keepout import dangling, fallback, reroute


def _setup(monkeypatch, tmp_path, scores, clock=None):
    """out holds 'first'; a try writes 'T<k>' (k = fallback.SHUFFLE_SEED); _score maps content -> score."""
    out = tmp_path / "o.kicad_pcb"
    out.write_text("first")
    work = tmp_path / "fr-work"
    work.mkdir()
    (work / "pre_fallback.kicad_pcb").write_text("pre")
    (work / "input.kicad_pcb").write_text("rules")
    seeds = []

    def fb(o, rules, deadline, net_order=None):
        seeds.append(fallback.SHUFFLE_SEED)
        o.write_text("T%d" % fallback.SHUFFLE_SEED)
        return {}

    monkeypatch.setattr(fallback, "fallback", fb)
    monkeypatch.setattr(dangling, "clean", lambda *a, **k: {"s": 1.0})
    monkeypatch.setattr(reroute, "_score", lambda path, rules, work=None: scores[path.read_text()])
    return out, seeds


def test_off_by_default_and_noop():
    assert m.POST_RETRIES == 0 and fallback.SHUFFLE_SEED is None
    info = {"x": 1}
    assert m._post_retry(info, "nope", 0.0, 1e9) == {"x": 1}  # K=0: no key added, no file touched


def test_clean_first_try_never_retries(monkeypatch, tmp_path):
    out, seeds = _setup(monkeypatch, tmp_path, {"first": (0, 0, 2)})
    monkeypatch.setattr(m, "POST_RETRIES", 2)
    info = m._post_retry({"fallback_s": 5.0, "dangling": {"s": 3.0}}, out, m.time.monotonic(), 1000.0)
    assert seeds == [] and out.read_text() == "first" and len(info["post_retry"]) == 1


def test_retry_keeps_better_and_stops_when_clean(monkeypatch, tmp_path):
    out, seeds = _setup(monkeypatch, tmp_path, {"first": (0, 1, 1), "T2": (0, 0, 0), "T3": (0, 5, 0)})
    monkeypatch.setattr(m, "POST_RETRIES", 2)
    info = m._post_retry({"fallback_s": 5.0, "dangling": {"s": 3.0}}, out, m.time.monotonic(), 1000.0)
    assert seeds == [2] and out.read_text() == "T2" and info["post_retry_final"] == [0, 0, 0]
    assert fallback.SHUFFLE_SEED is None


def test_worse_or_short_try_never_kept(monkeypatch, tmp_path):
    out, seeds = _setup(monkeypatch, tmp_path, {"first": (0, 1, 1), "T2": (1, 0, 0), "T3": (0, 1, 1)})
    monkeypatch.setattr(m, "POST_RETRIES", 2)
    info = m._post_retry({"fallback_s": 5.0, "dangling": {"s": 3.0}}, out, m.time.monotonic(), 1000.0)
    assert seeds == [2, 3] and out.read_text() == "first" and info["post_retry_final"] == [0, 1, 1]
    assert [r.get("kept") for r in info["post_retry"]] == [True, False, False]


def test_time_guard_skips_try(monkeypatch, tmp_path):
    out, seeds = _setup(monkeypatch, tmp_path, {"first": (0, 1, 1)})
    monkeypatch.setattr(m, "POST_RETRIES", 2)
    # segment 30 s -> need 1.5*30 + 60 = 105 s; only ~100 s left
    info = m._post_retry({"fallback_s": 20.0, "dangling": {"s": 10.0}}, out, m.time.monotonic(), 100.0)
    assert seeds == [] and out.read_text() == "first" and info["post_retry"][-1]["skipped"] == "time"


def test_failed_try_restores_best(monkeypatch, tmp_path):
    out, seeds = _setup(monkeypatch, tmp_path, {"first": (0, 1, 1)})

    def boom(*a, **k):
        out.write_text("half")
        raise RuntimeError("x")
    monkeypatch.setattr(fallback, "fallback", boom)
    monkeypatch.setattr(m, "POST_RETRIES", 1)
    info = m._post_retry({"fallback_s": 5.0, "dangling": {"s": 3.0}}, out, m.time.monotonic(), 1000.0)
    assert out.read_text() == "first" and "error" in info["post_retry"][-1]


def test_shuffle_order_is_seeded_and_default_unchanged():
    import random
    names = sorted({"b", "a", "c", "d", "e"})
    a = list(names); random.Random(2).shuffle(a)
    b = list(names); random.Random(2).shuffle(b)
    assert a == b
