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


def test_pad_with_close_neighbours_still_gets_a_start_point():
    """E074 step 5: a same-net pad and a fine-pitch neighbour closer than the clearance must not block the stub."""
    from router.bundle_core import stubs

    class CK:
        w, c, gap = 0.3, 0.3, 0.1
        bbox = (0, 0, 10, 10)
        pads = [((1.8, 1.8, 2.2, 2.2), None), ((5.8, 1.8, 6.2, 2.2), None),
                ((2.3, 1.8, 2.5, 2.2), None), ((1.8, 2.7, 2.2, 3.1), None)]
        padnet = ["A", "A", "A", "B"]
        padc = {3: 0.1}
        keep, edges = [], []

        class kept:
            @staticmethod
            def near(*a):
                return []

        def violations(self, *a, **k):
            return 0

    ck = CK()
    ix = stubs.Index(ck)
    P, Q = (2.0, 2.0), (6.0, 2.0)
    assert stubs._pt_ok(ck, ix, (2.15, 2.0), "F.Cu", "A", (P, Q))  # the same-net pad beside it is no obstacle
    assert not stubs._pt_ok(ck, ix, (2.15, 2.0), "F.Cu", "C", (P, Q))  # for another net it is
    assert stubs._pt_ok(ck, ix, (2.0, 2.9), "F.Cu", "A", (P, Q)) is False  # still 0.1 + half width from the foreign pad
    assert stubs.stub(ck, ix, "F.Cu", "A", P, Q, (P, Q), step=0.6)
