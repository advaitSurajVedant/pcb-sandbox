from router.fr_keepout.coarse_grid import CoarseGrid
from router.fr_keepout.corridors import place_corridors


def _grp(n, y, net):
    cs = [{"id": f"{net}{i}", "net": f"{net}{i}", "a": (1.0, y), "b": (11.0, y)} for i in range(n)]
    return cs, {"conns": [c["id"] for c in cs], "nets": [c["net"] for c in cs], "dir": (1.0, 0.0)}


def test_wider_first_and_left():
    grid = CoarseGrid((0, 0, 12, 4), 4.0, 1.0, ["F.Cu"])  # sides hold 4 lanes
    c1, g1 = _grp(3, 2.0, "a")
    c2, g2 = _grp(2, 2.0, "b")
    r = place_corridors([g2, g1], grid, None, c1 + c2)
    assert [p["group"] for p in r["placed"]] == [1]
    assert r["left"] == [0]


def test_layer_pick():
    grid = CoarseGrid((0, 0, 12, 4), 4.0, 1.0, ["F.Cu", "B.Cu"])
    grid.add_obstacle((3.0, 0.0, 5.0, 4.0), ["F.Cu"])
    c, g = _grp(2, 2.0, "a")
    r = place_corridors([g], grid, None, c)
    assert r["placed"][0]["layer"] == "B.Cu"
