from router.place import pin_rows as pr


def _chip(n=16, pitch=1.0):
    # 8 pins on the left column (x=0) and 8 on the right (x=10)
    pads = []
    for i in range(8):
        pads.append((str(i + 1), "S%d" % (i + 1), 0.0, i * pitch))
        pads.append((str(i + 9), "", 10.0, i * pitch))
    return {"pads": pads, "x": 5, "y": 3.5, "rot": 0, "size": 10}


def _res(x, y, net, rot=90):
    return {"pads": [("1", net, x, y - 0.5), ("2", "", x, y + 0.5)], "x": x, "y": y, "rot": rot, "size": 1.6}


def test_group_found_and_row():
    b = {"U1": _chip()}
    for i in range(4):
        b["R%d" % i] = _res(-3.0, i * 1.0, "S%d" % (i + 1))
    gs = pr.find_groups(b)
    assert len(gs) == 1 and gs[0]["side"] == "L" and gs[0]["parts"] == ["R0", "R1", "R2", "R3"]
    assert pr.in_row(gs[0], b)
    assert pr.mean_pin_length(gs[0], b) > 2.9


def test_scrambled_not_row():
    b = {"U1": _chip()}
    ys = [3.0, 0.0, 2.0, 1.0]
    for i in range(4):
        b["R%d" % i] = _res(-3.0, ys[i], "S%d" % (i + 1))
    g = pr.find_groups(b)[0]
    assert not pr.in_row(g, b)


def test_scattered_not_row_and_small_group_dropped():
    b = {"U1": _chip()}
    for i in range(4):
        b["R%d" % i] = _res(-3.0 - 6 * (i % 2), i * 1.0, "S%d" % (i + 1))
    assert not pr.in_row(pr.find_groups(b)[0], b)
    c = {"U1": _chip(), "R0": _res(-3, 0, "S1"), "R1": _res(-3, 1, "S2")}
    assert pr.find_groups(c) == []
