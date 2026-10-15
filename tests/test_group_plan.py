from router.fr_keepout.groups import find_groups
from router.fr_keepout.coarse_grid import CoarseGrid

P = 0.4


def bus(n, y0=0.0, dy=0.4, x0=0.0, x1=20.0, net="n"):
    return [{"id": f"{net}{i}", "net": f"{net}{i}", "a": (x0, y0 + i * dy), "b": (x1, y0 + i * dy)}
            for i in range(n)]


def test_bus_one_group():
    g = find_groups(bus(6), P)
    # seed reach limits a group (no chaining)
    assert sum(len(x["conns"]) for x in g) >= 5 and len(g) <= 2


def test_far_apart_not_grouped():
    g = find_groups(bus(3) + bus(3, y0=30.0, net="m"), P)
    assert len(g) == 2 and all(len(x["conns"]) == 3 for x in g)


def test_same_net_not_grouped():
    c = [{"id": "a", "net": "x", "a": (0, 0), "b": (20, 0)}, {"id": "b", "net": "x", "a": (0, .4), "b": (20, .4)}]
    assert find_groups(c, P) == []


def test_perpendicular_not_grouped():
    c = [{"id": "a", "net": "x", "a": (0, 0), "b": (20, 0)}, {"id": "b", "net": "y", "a": (10, -10), "b": (10, 10)}]
    assert find_groups(c, P) == []


def test_split_by_max_lanes():
    g = find_groups(bus(10), P, max_lanes=4)
    assert all(len(x["conns"]) <= 4 for x in g)


def test_end_rule_with_bend():
    c = [{"id": "a", "net": "x", "a": (0, 0), "b": (20, 15)}, {"id": "b", "net": "y", "a": (0.5, 0), "b": (20, 15.5)}]
    assert len(find_groups(c, P)) == 1


def test_grid_capacity_and_block():
    g = CoarseGrid((0, 0, 10, 10), 1.6, 0.4, ["F", "B"])
    assert g.nx == 7 and g.capacity("h", "F", 0, 0) == 4
    g.add_obstacle((1.5, 0.0, 1.8, 0.8), ["F"])
    assert g.capacity("h", "F", 0, 0) == 2 and g.capacity("h", "B", 0, 0) == 4
    assert g.capacity("v", "F", 0, 0) == 4
    assert g.capacity("h", "F", g.nx - 1, 0) == 0
    assert len(g.neighbours(0, 0)) == 2 and len(g.neighbours(3, 3)) == 4


def test_track_through_cell():
    g = CoarseGrid((0, 0, 10, 10), 1.6, 0.4, ["F", "B"])
    g.add_segment(0.0, 0.4, 4.0, 0.4, 0.4, ["F"])  # horizontal track through cells (0..2, 0)
    assert g.capacity("h", "F", 0, 0) == 3 and g.capacity("h", "B", 0, 0) == 4
    assert g.capacity("h", "F", 0, 2) == 4
    g.add_board({"clearance": 0.2, "obstacles": [], "keepouts": [((4.6, 5.0, 5.0, 8.0), ["B"])],
                 "edges": [], "segments": []}, ["F", "B"])
    assert g.capacity("h", "B", 2, 3) < 4 and g.capacity("h", "F", 2, 3) == 4
