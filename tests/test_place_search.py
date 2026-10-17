"""joint-search v2 place mode: value order, tie rule, time rule, pair, pin copy. No routing (fakes)."""
import time
from pathlib import Path

from eval import e2e
from router.search import place_search as ps

S0, ICM, SP0, SP3 = "placed-2.0", "placed-2.0+icm", "placed-0.0", "placed-3.0"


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


def _fake(tmp_path, values, sleep=0.0, killed=()):
    inp = tmp_path / "in.kicad_pcb"
    inp.write_text("in")
    fx = tmp_path / "fixed.json"
    fx.write_text("{}")

    def place_fn(i, f, o, sp, lg, lim=300.0, extra=()):
        o.write_text("placed-%s" % sp + ("+icm" if extra else ""))
        return True

    def router_fn(placed, routed, limit):
        txt = placed.read_text()
        if sleep:
            time.sleep(sleep)
        if txt in killed:
            return "timeout", 275.0
        routed.write_text("r")
        return "ok", 10.0

    def value_fn(routed, placed, deadline):
        return values[placed.read_text()]
    return inp, fx, place_fn, router_fn, value_fn


def _run(tmp_path, vals, name="o", budget=400, pair=True, **kw):
    inp, fx, pf, rf, vf = _fake(tmp_path, vals, **kw)
    out = tmp_path / name / "out.kicad_pcb"
    log = ps.search(inp, fx, out, budget, tmp_path / ("w" + name), rf, vf, pf, pair=pair, p0_fn=lambda p: True)
    return log, out


def test_best_returned_and_tie_returns_state0(tmp_path):
    vals = {S0: (0, 2, 0), ICM: (0, 2, 0), SP0: (0, 2, 0), SP3: (0, 1, 5)}
    log, out = _run(tmp_path, vals)
    assert log["returned"] == "spread3" and out.read_text() == SP3
    vals = {k: (0, 2, 0) for k in vals}
    log, out = _run(tmp_path, vals, "o2")
    assert log["returned"] == ps.STATE0[0] and out.read_text() == S0


def test_icm4_strictly_better_returns_icm4(tmp_path):
    log, out = _run(tmp_path, {S0: (0, 3, 0), ICM: (0, 1, 0), SP0: (0, 2, 0), SP3: (0, 3, 0)})
    assert log["returned"] == "icm4" and out.read_text() == ICM
    assert [t["setting"] for t in log["trials"]][:2] == [ps.STATE0[0], "icm4"]
    assert log["pair"] is True
    for t in log["trials"][:2]:
        assert {"start_s", "end_s", "killed", "sha256"} <= set(t)


def test_icm4_tie_returns_state0_bytes(tmp_path):
    log, out = _run(tmp_path, {S0: (0, 3, 0), ICM: (0, 3, 0), SP0: (0, 3, 0), SP3: (0, 3, 0)})
    assert log["returned"] == ps.STATE0[0] and out.read_text() == S0


def test_state0_killed_icm4_complete_returns_icm4(tmp_path):
    log, out = _run(tmp_path, {ICM: (0, 0, 0)}, killed=(S0,))
    assert log["returned"] == "icm4" and out.read_text() == ICM
    assert log["trials"][0]["killed"] is True and log["trials"][0]["value"] is None


def test_both_without_value_returns_state0(tmp_path):
    log, out = _run(tmp_path, {}, killed=(S0, ICM), budget=300)
    assert log["returned"] == ps.STATE0[0] and log["value"] is None and out.read_text() == S0


def test_state0_complete_starts_nothing_else(tmp_path):
    log, out = _run(tmp_path, {S0: (0, 0, 0), ICM: (0, 0, 0)})
    assert log["returned"] == ps.STATE0[0]
    assert [t["setting"] for t in log["trials"]] == [ps.STATE0[0], "icm4"]


def test_pair_overlaps_in_time(tmp_path):
    t = time.monotonic()
    log, _ = _run(tmp_path, {S0: (0, 1, 0), ICM: (0, 2, 0), SP0: (0, 1, 0), SP3: (0, 1, 0)}, sleep=1.0)
    assert log["trials"][0]["start_s"] < log["trials"][1]["end_s"]
    a, b = log["trials"][0], log["trials"][1]
    assert a["start_s"] < b["end_s"] and b["start_s"] < a["end_s"]
    assert a["end_s"] - a["start_s"] < 1.8 and b["end_s"] - b["start_s"] < 1.8
    assert time.monotonic() - t < 1.8 + 2.2   # pair 1 s, then spread0 and spread3 one after the other


def test_pair_off_goes_one_by_one(tmp_path):
    log, out = _run(tmp_path, {S0: (0, 3, 0), ICM: (0, 1, 0), SP0: (0, 1, 0), SP3: (0, 0, 0)}, pair=False)
    assert log["pair"] is False and log["returned"] == "spread3" and out.read_text() == SP3


def test_time_rule_no_spread_trial_when_slow(tmp_path):
    vals = {S0: (0, 2, 0), ICM: (0, 2, 0), SP0: (0, 0, 0), SP3: (0, 0, 0)}
    inp, fx, pf, _, vf = _fake(tmp_path, vals)

    def slow(placed, routed, limit):
        routed.write_text("r")
        return "ok", 240.0
    out = tmp_path / "out.kicad_pcb"
    log = ps.search(inp, fx, out, 300, tmp_path / "w", slow, vf, pf, p0_fn=lambda p: True)
    assert log["returned"] == ps.STATE0[0]
    assert all(t["status"] == "no time" for t in log["trials"][2:])


def test_p0_failure_not_routed(tmp_path):
    inp, fx, pf, rf, vf = _fake(tmp_path, {S0: (0, 3, 0), ICM: (0, 0, 0)})
    out = tmp_path / "out.kicad_pcb"
    log = ps.search(inp, fx, out, 400, tmp_path / "w", rf, vf, pf, p0_fn=lambda p: p.read_text() == S0)
    assert log["returned"] == ps.STATE0[0]
    assert log["trials"][1]["status"] == "P0 failed"


def test_placer_limit_is_time_left(tmp_path):
    inp, fx, _, rf, vf = _fake(tmp_path, {S0: (0, 2, 0), ICM: (0, 2, 0), SP0: (0, 2, 0), SP3: (0, 2, 0)})
    lims = []

    def pf(i, f, o, sp, lg, lim, extra=()):
        lims.append(lim)
        o.write_text("placed-%s" % sp + ("+icm" if extra else ""))
        return True
    ps.search(inp, fx, tmp_path / "out.kicad_pcb", 100, tmp_path / "w", rf, vf, pf, p0_fn=lambda p: True)
    assert lims and lims[0] <= 75 and all(1.0 <= x <= 75 for x in lims)
    lims.clear()
    ps.search(inp, fx, tmp_path / "out2.kicad_pcb", 1000, tmp_path / "w2", rf, vf, pf, p0_fn=lambda p: True)
    assert max(lims) == 300.0


def _commands(tmp_path, monkeypatch, copper_contact):
    """Placer commands of all four states, through the real place_with (placer process faked)."""
    seen = []

    def fake_run(cmd, cwd, limit_s, log):
        seen.append(list(cmd))
        Path(cmd[5]).write_text("p%d" % len(seen))     # distinct bytes per state
        return "ok", 0.1
    monkeypatch.setattr(ps, "_run", fake_run)
    inp = tmp_path / "in.kicad_pcb"
    inp.write_text("in")
    fx = tmp_path / "fixed.json"
    fx.write_text("{}")

    def rf(placed, routed, limit):
        routed.write_text("r")
        return "ok", 1.0
    log = ps.search(inp, fx, tmp_path / "o" / "out.kicad_pcb", 900, tmp_path / "w", rf, lambda *a: (0, 3, 0),
                    pair=True, p0_fn=lambda p: True, copper_contact=copper_contact)
    return seen, log


def test_switch_off_commands_equal_v2(tmp_path, monkeypatch):
    seen, log = _commands(tmp_path, monkeypatch, False)
    assert len(seen) == 4 and log["version"] == 2
    exp = [("2", []), ("2", ["--ic-margin", "4"]), ("0", []), ("3", [])]
    for cmd, (sp, extra) in zip(seen, exp):
        assert cmd[1:3] == ["-m", "router.place.placer"]
        assert cmd[6:] == ["--budget-s", "300", "--channel", "1", "--spread", sp] + extra


def test_switch_on_every_state_carries_it(tmp_path, monkeypatch):
    off, _ = _commands(tmp_path, monkeypatch, False)
    (tmp_path / "b").mkdir()
    on, log = _commands(tmp_path / "b", monkeypatch, True)
    assert len(on) == 4 and log["version"] == 3 and log["copper_contact"] is True
    for a, b in zip(off, on):
        assert b[-1] == "--copper-contact" and b[:-1][6:] == a[6:]


def test_v4_order_spread3_first_and_stop_when_complete(tmp_path):
    vals = {S0: (0, 1, 0), ICM: (0, 1, 0), SP0: (0, 0, 0), SP3: (0, 0, 0)}
    inp, fx, pf, rf, vf = _fake(tmp_path, vals)
    out = tmp_path / "o4" / "out.kicad_pcb"
    log = ps.search(inp, fx, out, 400, tmp_path / "w4", rf, vf, pf, p0_fn=lambda p: True, v4=True)
    assert log["version"] == 4 and log["returned"] == "spread3" and out.read_text() == SP3
    assert [t["setting"] for t in log["trials"]] == [ps.STATE0[0], "spread3"]   # complete at once: spread0, icm4 not tried


def test_wide_routes_all_variants_together_and_picks_best(tmp_path):
    vals = {S0: (0, 3, 0), SP3: (0, 2, 0), SP0: (0, 1, 0), ICM: (0, 2, 0)}
    inp, fx, pf, rf, vf = _fake(tmp_path, vals, sleep=0.3)
    out = tmp_path / "o" / "out.kicad_pcb"
    t0 = time.monotonic()
    log = ps.search(inp, fx, out, 400, tmp_path / "w", rf, vf, pf, pair=True, p0_fn=lambda p: True, v4=True, wide=True)
    assert log["returned"] == "spread0"
    assert [t["setting"] for t in log["trials"]] == ["v4-spread2", "spread3", "spread0", "icm4"]
    assert time.monotonic() - t0 < 1.0   # 4 routes of 0.3 s overlapped
    assert all(t["status"] == "ok" for t in log["trials"])


def test_wide_off_is_pair_only(tmp_path):
    vals = {S0: (0, 3, 0), SP3: (0, 2, 0), SP0: (0, 1, 0), ICM: (0, 2, 0)}
    inp, fx, pf, rf, vf = _fake(tmp_path, vals)
    out = tmp_path / "o" / "out.kicad_pcb"
    log = ps.search(inp, fx, out, 30, tmp_path / "w", rf, vf, pf, pair=True, p0_fn=lambda p: True, v4=True)
    assert log["returned"] == "spread3"   # budget too small for a third route: pair only


def test_trial_router_v34_switch():
    import json
    from pathlib import Path as P
    v34 = json.loads((P(__file__).parents[1] / "registry/runs/2026-10-16-builder-v34.json").read_text())
    assert ps.TRIAL_ROUTERS["v21"] is ps.INNER_ROUTER   # default unchanged
    cmd = ps.INNER_ROUTER_V34["command"]
    assert cmd[:len(ps.INNER_ROUTER["command"])] == ps.INNER_ROUTER["command"]
    assert cmd[len(ps.INNER_ROUTER["command"]):] == v34["config"]["switches"]
    assert ps.INNER_ROUTER_V34["commit"] == "3d4a87c3"


def test_route_value_uses_inner(tmp_path, monkeypatch):
    seen = {}
    monkeypatch.setattr(ps, "_run", lambda cmd, cwd, lim, log: (seen.setdefault("c", cmd), ("fail", 0.1))[1])
    ps.route_value(tmp_path / "a.kicad_pcb", tmp_path / "w", 10, 0, inner=ps.INNER_ROUTER_V34)
    assert "--fr-ripup" in seen["c"]
    seen.clear()
    ps.route_value(tmp_path / "a.kicad_pcb", tmp_path / "w", 10, 0)
    assert "--fr-ripup" not in seen["c"]
