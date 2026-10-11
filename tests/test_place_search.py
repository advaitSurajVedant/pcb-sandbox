"""joint-search v2 place mode: value order, tie rule, time rule, pin copy. No routing."""
from eval import e2e
from router.search import place_search as ps


def test_inner_router_copy_equals_pin():
    assert ps.INNER_ROUTER == e2e.INNER_ROUTER


def test_value_order_and_tie():
    assert ps.better((0, 0, 0), (0, 1, 0))
    assert ps.better((0, 3, 0), (1, 0, 0)) is True
    assert ps.better((1, 0, 0), (0, 3, 0)) is False
    assert ps.better((0, 1, 0), (0, 1, 1)) is True
    assert ps.better((0, 1, 1), (0, 1, 1)) is False   # a tie stays with the earlier state
    assert ps.better(None, (0, 0, 0)) is False
    assert ps.better((9, 9, 9), None) is True


def test_trial_fits():
    assert ps.trial_fits(200, 100, 20)
    assert not ps.trial_fits(140, 100, 20)
    assert ps.trial_fits(100 + 20 + ps.MARGIN_S, 100, 20)


def _fake(tmp_path, values):
    inp = tmp_path / "in.kicad_pcb"
    inp.write_text("in")
    fx = tmp_path / "fixed.json"
    fx.write_text("{}")

    def place_fn(i, f, o, sp, lg, lim=300.0):
        o.write_text("placed-%s" % sp)
        return True

    def router_fn(placed, routed, limit):
        routed.write_text("r")
        return "ok", 10.0

    def value_fn(routed, placed, deadline):
        return values[placed.read_text()]
    return inp, fx, place_fn, router_fn, value_fn


def test_best_returned_and_tie_stays_earlier(tmp_path):
    vals = {"placed-2.0": (0, 2, 0), "placed-0.0": (0, 2, 0), "placed-3.0": (0, 1, 5), "placed-1.0": (0, 1, 5)}
    inp, fx, pf, rf, vf = _fake(tmp_path, vals)
    out = tmp_path / "o" / "out.kicad_pcb"
    log = ps.search(inp, fx, out, 400, tmp_path / "w", rf, vf, pf)
    assert log["returned"] == "spread3" and out.read_text() == "placed-3.0"   # spread1 ties spread3
    vals2 = {k: (0, 2, 0) for k in vals}
    inp, fx, pf, rf, vf = _fake(tmp_path, vals2)
    log = ps.search(inp, fx, out, 400, tmp_path / "w2", rf, vf, pf)
    assert log["returned"] == ps.STATE0[0] and out.read_text() == "placed-2.0"


def test_clean_state0_returns_at_once(tmp_path):
    inp, fx, pf, rf, vf = _fake(tmp_path, {"placed-2.0": (0, 0, 0)})
    out = tmp_path / "out.kicad_pcb"
    log = ps.search(inp, fx, out, 400, tmp_path / "w", rf, vf, pf)
    assert log["returned"] == ps.STATE0[0] and len([t for t in log["trials"] if "route_s" in t]) == 1


def test_time_rule_no_trial_when_slow(tmp_path):
    vals = {"placed-2.0": (0, 2, 0), "placed-0.0": (0, 0, 0), "placed-3.0": (0, 0, 0), "placed-1.0": (0, 0, 0)}
    inp, fx, pf, _, vf = _fake(tmp_path, vals)

    def slow(placed, routed, limit):
        routed.write_text("r")
        return "ok", 240.0
    out = tmp_path / "out.kicad_pcb"
    log = ps.search(inp, fx, out, 300, tmp_path / "w", slow, vf, pf)
    assert log["returned"] == ps.STATE0[0]
    assert all(t["status"] == "no time" for t in log["trials"][1:])


def test_state0_without_value_returns_state0(tmp_path):
    inp, fx, pf, _, vf = _fake(tmp_path, {})

    def killed(placed, routed, limit):
        return "timeout", 275.0
    out = tmp_path / "out.kicad_pcb"
    log = ps.search(inp, fx, out, 300, tmp_path / "w", killed, vf, pf)
    assert log["returned"] == ps.STATE0[0] and log["value"] is None and out.read_text() == "placed-2.0"


def test_placer_limit_is_time_left(tmp_path):
    inp, fx, _, rf, vf = _fake(tmp_path, {"placed-2.0": (0, 2, 0), "placed-0.0": (0, 2, 0),
                                          "placed-3.0": (0, 2, 0), "placed-1.0": (0, 2, 0)})
    lims = []

    def pf(i, f, o, sp, lg, lim):
        lims.append(lim)
        o.write_text("placed-%s" % sp)
        return True
    ps.search(inp, fx, tmp_path / "out.kicad_pcb", 100, tmp_path / "w", rf, vf, pf)
    assert lims and lims[0] <= 75 and all(1.0 <= x <= 75 for x in lims)
    lims.clear()
    ps.search(inp, fx, tmp_path / "out2.kicad_pcb", 1000, tmp_path / "w2", rf, vf, pf)
    assert max(lims) == 300.0
