from router import e610_fanout_pick as P


def row(o, s=0, d=0):
    return {"opens": o, "shorts": s, "drc": d}


def test_pick_order():
    assert P.pick(row(8), row(0))[1] == "second"          # PSLab
    assert P.pick(row(12), row(17))[1] == "first"         # karabas
    assert P.pick(row(5, 0, 0), row(5, 0, 3))[1] == "first"
    assert P.pick(row(5, 1), row(5, 0))[1] == "second"   # shorts break an opens tie
    assert P.pick(row(0), row(0, 0, 0))[1] == "first"     # clean never switches
    assert P.pick(row(26), row(16, 0, 47))[1] == "second"  # opens first, as the plan says


def test_run_switch(monkeypatch):
    calls = []
    f = lambda: calls.append(1) or row(0)
    monkeypatch.delenv(P.SWITCH, raising=False)
    assert P.run(row(8), f)[0] == row(8) and not calls
    monkeypatch.setenv(P.SWITCH, "1")
    assert P.run(row(0), f)[0] == row(0) and not calls
    assert P.run(row(8), f)[0]["opens"] == 0 and calls


def test_fix_drill():
    t = "(via\n (at 1 1)\n (size 0.64)\n (drill 0.3040)\n (layers))\n(via (size 1) (drill 0.4))"
    out, n = P.fix_via_drill(t, 0.3048)
    assert n == 1 and "(drill 0.3058)" in out and "(drill 0.4)" in out
