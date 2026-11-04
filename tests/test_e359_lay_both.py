from router.fr_keepout import lay_both as lb


def lane(n):
    return {"lanes": [{"pts": [[0, 0], [n, 0]]}, {"pts": [[0, 1], [0, 2]], "pts2": [[0, 2], [3, 2]]}]}


def test_laid_mm():
    assert abs(lb.laid_mm(lane(10)) - 14) < 1e-9


def test_pick_more_mm_and_ties_and_fail():
    assert lb.pick([("coarse", lane(5)), ("fine", lane(9))]) == 1
    assert lb.pick([("coarse", lane(9)), ("fine", lane(9))]) == 0
    assert lb.pick([("coarse", None), ("fine", lane(1))]) == 1
    assert lb.pick([("coarse", None), ("fine", None)]) is None
