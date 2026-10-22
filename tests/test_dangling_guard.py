"""pcb-7ji9 (v42): --dangling-keep-connected undoes a deletion round that raises the open count."""
from router.fr_keepout import __main__ as m
from router.fr_keepout import dangling


def _setup(monkeypatch, tmp_path, reports):
    f = tmp_path / "o.kicad_pcb"
    f.write_text("full")
    tree = dict(cur=["own", "in"])
    monkeypatch.setattr(dangling.geom, "copper", lambda t: ["in"] if t == "INP" else [])
    monkeypatch.setattr(dangling.geom, "uuid_of", lambda c: c)
    monkeypatch.setattr(dangling.drc, "_is_excluded", lambda v: False)
    monkeypatch.setattr(dangling.sexpr, "parse_file", lambda p: "INP" if p.name == "i" else tree["cur"][:])
    monkeypatch.setattr(dangling.sexpr, "head", lambda c: "segment")
    monkeypatch.setattr(dangling.geom, "COPPER_KINDS", {"segment"})

    def write(t, p):
        tree["cur"] = list(t)
        p.write_text("after:" + ",".join(t))
    monkeypatch.setattr(dangling.metrics, "_write", write)
    it = iter(reports)
    return f, (lambda: next(it))


def _rep(opens, names=()):
    viol = dict(type="track_dangling", items=[dict(uuid=n) for n in names])
    return dict(unconnected=opens, report=dict(violations=[viol]))


def test_flag_off_by_default():
    assert m.DANGLING_KEEP is False


def test_round_that_opens_a_net_is_undone(monkeypatch, tmp_path):
    f, run = _setup(monkeypatch, tmp_path, [_rep(0, ["own"]), _rep(1), _rep(0)])
    info = dangling.clean(f, f, tmp_path / "i", 1e9, clock=lambda: 0.0, keep_connected=True, run_drc=run)
    assert f.read_text() == "full" and info["deleted"] == 0
    assert info["guard"]["undone"] == 1 and info["guard"]["opens_after"] == 0


def test_round_that_keeps_opens_is_kept(monkeypatch, tmp_path):
    f, run = _setup(monkeypatch, tmp_path, [_rep(2, ["own"]), _rep(2)])
    info = dangling.clean(f, f, tmp_path / "i", 1e9, clock=lambda: 0.0, keep_connected=True, run_drc=run)
    assert f.read_text() == "after:in" and info["deleted"] == 1 and info["guard"]["undone"] == 0
