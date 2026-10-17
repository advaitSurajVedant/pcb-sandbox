"""joint-search-v7 open-moves: variant plans, fixed parts, off = base output, on = a better variant wins. No routing."""
from router.search import open_moves as om
from router.search import place_search as ps
from tests.test_place_search import S0, ICM, SP0, SP3, _fake


def _parts():
    free = lambda u, r, n, fr=True: {"uuid": u, "ref": r, "free": fr, "x": 10.0, "y": 20.0, "rot0": 90.0,
                                     "var": [{"pads": [["N", 0, 0]] * n}] if fr else None}
    return [free("u1", "R1", 2), free("u2", "U1", 8), free("u3", "J1", 4, False)]


def _key(ref, n):
    return f"uuid-{ref}|{ref}|{n}|0,0"


def test_candidates_fewer_pads_and_fixed_hands_over():
    parts = _parts()
    opens = [([_key("R1", 1)], [_key("U1", 3)]), ([_key("J1", 1)], [_key("U1", 4), _key("R1", 2)])]
    c = om.candidates(opens, parts)
    assert [p["ref"] for p in c] == ["R1", "U1"]       # R1: 1 open (fewer pads) ; U1 via the fixed J1: 1 open
    assert all(p["free"] for p in c)


def test_fixed_part_never_moves():
    parts = _parts()
    assert om.plans(parts[2]) == []
    opens = [([_key("J1", 1)], [_key("J1", 2)])]       # only a fixed part at both ends
    assert om.variant_plans(opens, parts) == []
    for name, plan in om.variant_plans([([_key("R1", 1)], [_key("U1", 1)])], parts):
        assert "u3" not in plan


def test_plans_shape():
    pl = om.plans(_parts()[0], 1.0)
    assert len(pl) == 10
    d = dict(pl)
    assert d["R1-e1"] == (11.0, 20.0, 90.0) and d["R1-n2"] == (10.0, 18.0, 90.0)
    assert d["R1-r90"] == (10.0, 20.0, 180.0) and d["R1-r180"] == (10.0, 20.0, 270.0)


def test_variant_cap_and_round_robin():
    parts = _parts()
    opens = [([_key("R1", 1)], [_key("U1", 1)]), ([_key("U1", 2)], [_key("R1", 2)])]
    vp = om.variant_plans(opens, parts, 1.0, 5)
    assert len(vp) == 5
    assert {next(iter(p)) for _, p in vp} == {"u1", "u2"}


def _search(tmp_path, vals, open_fn=None, open_moves=False, name="o", budget=400):
    inp, fx, pf, rf, vf = _fake(tmp_path, vals)
    out = tmp_path / name / "out.kicad_pcb"
    log = ps.search(inp, fx, out, budget, tmp_path / ("w" + name), rf, vf, pf, p0_fn=lambda p: True, wide=True,
                    open_moves=open_moves, open_fn=open_fn)
    return log, out


def _open_fn(calls):
    def fn(inp, placed, fixed, legal, wd, p0):
        calls.append(placed.read_text())
        d = wd / "open-x"
        d.mkdir()
        (d / "placed.kicad_pcb").write_text("open-1")
        return [("open-x", d / "placed.kicad_pcb")]
    return fn


def test_off_is_base_output(tmp_path):
    vals = {S0: (0, 2, 0), ICM: (0, 2, 0), SP0: (0, 2, 0), SP3: (0, 2, 0), "open-1": (0, 0, 0)}
    calls = []
    log, out = _search(tmp_path, vals, _open_fn(calls), open_moves=False)
    assert calls == [] and "open_moves" not in log and log["returned"] == ps.STATE0[0] and out.read_text() == S0


def test_on_better_variant_wins_and_tie_keeps_base(tmp_path):
    vals = {S0: (0, 2, 0), ICM: (0, 2, 0), SP0: (0, 2, 0), SP3: (0, 2, 0), "open-1": (0, 1, 0)}
    calls = []
    log, out = _search(tmp_path, vals, _open_fn(calls), open_moves=True)
    assert calls == [S0] and log["returned"] == "open-x" and out.read_text() == "open-1"
    assert log["open_moves"]["variants"] == ["open-x"]
    vals["open-1"] = (0, 2, 0)
    log, out = _search(tmp_path, vals, _open_fn([]), open_moves=True, name="o2")
    assert log["returned"] == ps.STATE0[0] and out.read_text() == S0


def test_on_complete_or_no_time_skips(tmp_path):
    vals = {S0: (0, 0, 0), ICM: (0, 0, 0), SP0: (0, 0, 0), SP3: (0, 0, 0), "open-1": (0, 0, 0)}
    calls = []
    log, _ = _search(tmp_path, vals, _open_fn(calls), open_moves=True)
    assert calls == [] and "open_moves" not in log
    vals = {k: (0, 2, 0) for k in vals}
    log, _ = _search(tmp_path, vals, _open_fn(calls), open_moves=True, name="o3", budget=40)
    assert calls == [] and log["open_moves"]["status"] == "no time"
