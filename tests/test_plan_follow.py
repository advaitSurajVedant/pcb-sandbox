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


def test_confine_blocks_stub_nodes():
    from router.bundle_core import stubs

    class CK:
        w, c, gap = 0.2, 0.2, 0.1
        bbox = (0, 0, 10, 10)
        pads, keep, edges = [], [], []

        class kept:
            @staticmethod
            def near(*a):
                return []

        def violations(self, *a, **k):
            return 0

    ck = CK()
    ix = stubs.Index(ck)
    P, Q = (1.0, 1.0), (3.0, 1.0)
    assert stubs.stub(ck, ix, "F.Cu", "n", P, Q, (P, Q), step=0.4, confine=lambda q: q[1] < 1.1)
    assert stubs.stub(ck, ix, "F.Cu", "n", P, Q, (P, Q), step=0.4, confine=lambda q: q[0] < 1.5) is None
