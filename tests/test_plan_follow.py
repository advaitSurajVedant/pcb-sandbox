from router.plan.follow import Sub, _tiles


class G:
    def neighbours(self, ix, iy):
        return [(ix + 1, iy, "h", ix, iy), (ix, iy + 1, "v", ix, iy)]


def test_tiles_of_edges():
    W, H = 4, 3
    N = W * H
    # E edge of layer 1 at tile (1,2): index N + 2*W + 1 ; S edge layer 0 at (0,0) ; via at (3,1)
    got = _tiles([("E", N + 2 * W + 1), ("S", 0), ("V", 1 * W + 3)], W, H)
    assert got == {(1, 2), (2, 2), (0, 0), (0, 1), (3, 1)}


def test_sub_filters_neighbours():
    s = Sub(G(), {(0, 0), (0, 1)})
    assert [n[:2] for n in s.neighbours(0, 0)] == [(0, 1)]
