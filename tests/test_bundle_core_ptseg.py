import itertools
import random

from router.bundle_core.stubs import pt_seg_lt
from router.fr_keepout.lanes import seg_seg


def test_pt_seg_lt_matches_seg_seg():
    rnd = random.Random(3)
    for _ in range(3000):
        p = (rnd.uniform(0, 10), rnd.uniform(0, 10))
        a = (rnd.uniform(0, 10), rnd.uniform(0, 10))
        b = (rnd.uniform(0, 10), rnd.uniform(0, 10))
        d = rnd.uniform(0.05, 3)
        assert pt_seg_lt(p[0], p[1], a[0], a[1], b[0], b[1], d) == (seg_seg(p, p, a, b) < d)
    for p, a, b in itertools.product([(1, 1), (0, 0)], [(0, 0), (2, 0)], [(2, 0), (1, 1)]):
        assert pt_seg_lt(p[0], p[1], a[0], a[1], b[0], b[1], 0.1) == (seg_seg(p, p, a, b) < 0.1)
