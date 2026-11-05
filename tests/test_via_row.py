import math
from router.fr_keepout.via_row import row_positions, min_gap


def test_row_plain():
    pts = row_positions((0, 0), (1, 0), 5, 1.27, 0.6, 0.2)
    assert len(pts) == 5 and min_gap(pts) >= 0.8 - 1e-9
    assert all(abs(p[0]) < 1e-9 for p in pts)  # straight row across a +x ribbon


def test_row_staggered_clearance():
    pts = row_positions((10, 5), (0, 1), 8, 0.5, 0.6, 0.2)
    assert len(pts) == 8 and min_gap(pts) >= 0.8 - 1e-9
    xs = {round(p[0], 3) for p in pts}
    assert len(xs) > 1  # staggered along the ribbon


def test_row_width_is_pitch():
    pts = row_positions((0, 0), (1, 0), 4, 1.0, 0.6, 0.2)
    ys = sorted(p[1] for p in pts)
    assert all(abs(ys[i + 1] - ys[i] - 1.0) < 1e-9 for i in range(3))
