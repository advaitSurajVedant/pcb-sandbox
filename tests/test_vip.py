from router.bundle_core import vip


def test_off_by_default():
    assert vip.ON is False


def test_candidates_centre_first():
    class CK:
        pads = [((0.0, 0.0, 1.0, 1.0), ())]

    class IX:
        def near(self, p):
            return [0]
    c = vip._cands(CK(), IX(), (0.5, 0.5), "n", 0.6)
    assert c[0][0] == "centre" and all(0 <= q[0] <= 1 for _, q in c)
