from router.fr_keepout import e360_reserve as r

G = 0.125
ridx = lambda x, y: (int(round(y / G)), int(round(x / G)))


def test_outer_in():
    assert r.outer_in([0, 1, 2, 3, 4]) == [0, 4, 1, 3, 2]
    assert r.outer_in([7]) == [7] and r.outer_in([]) == []


def test_lane_skips_pin_ends():
    ii, jj = r.lane_cells((0, 0), (10, 0), G, ridx, 1.5)
    assert ii.size and (ii == 0).all() and jj.min() >= 12 and jj.max() <= 68
    assert r.lane_cells((0, 0), (2, 0), G, ridx, 1.5)[0].size == 0


def test_reserved_blocks_and_empty():
    lane = r.lane_cells((0, 0), (10, 0), G, ridx)
    m = r.reserved_window([lane], (0, 5, 0, 90), 1)
    assert m[0, 40] and m[1, 40] and not m[3, 40] and not m[0, 5]
    assert not r.reserved_window([], (0, 5, 0, 90), 1).any()
    assert not r.reserved_window([lane], (20, 30, 0, 90), 1).any()
