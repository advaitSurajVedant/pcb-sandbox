import random
from router.bundle_core.stubs import pt_rect
from router.fr_keepout.lanes import seg_rect


def test_pt_rect_matches_seg_rect():
    rnd = random.Random(1)
    for _ in range(2000):
        x0, y0 = rnd.uniform(-5, 5), rnd.uniform(-5, 5)
        r = (x0, y0, x0 + rnd.uniform(0, 3), y0 + rnd.uniform(0, 3))
        p = (rnd.uniform(-8, 8), rnd.uniform(-8, 8))
        assert abs(pt_rect(p, r) - seg_rect(p, p, r)) < 1e-9
