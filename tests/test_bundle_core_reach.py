from router.bundle_core import reach


def _d():
    return {"width": 0.2, "clearance": 0.2, "netcls": {}, "keepouts": [], "edges": [], "bbox": (0, 0, 20, 20),
            "obstacles": [((2.8, 4.8, 3.2, 5.2), None), ((6.8, 4.8, 7.2, 5.2), None)]}


def _lane(conn, net, layer, poly):
    return {"net": net, "layer": layer, "poly": poly, "conn": conn, "width": 0.2}


C = {"id": "n#0", "net": "N", "a": (3.0, 5.0), "b": (7.0, 5.0)}


def test_ribbon_that_cuts_a_net_is_yielded_and_one_beside_is_not():
    d = _d()
    rb = [{"conns": ["r1", "r2"]}, {"conns": ["s1"]}]
    lanes = [_lane("r1", "R1", "F.Cu", [(5.0, 0.8), (5.0, 19.2)]), _lane("r2", "R2", "B.Cu", [(5.0, 0.8), (5.0, 19.2)]),
             _lane("s1", "S", "F.Cu", [(1.0, 15.0), (19.0, 15.0)])]
    gone = reach.yield_walls(d, rb, lanes, [], [], [C])
    assert gone == {"r1", "r2"}
    assert [ln["conn"] for ln in lanes] == ["s1"]


def test_nothing_yielded_when_the_net_has_a_path():
    d = _d()
    rb = [{"conns": ["s1"]}]
    lanes = [_lane("s1", "S", "F.Cu", [(1.0, 15.0), (19.0, 15.0)])]
    assert reach.yield_walls(d, rb, lanes, [], [], [C]) == set()
    assert len(lanes) == 1
