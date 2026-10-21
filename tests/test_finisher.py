from router.fr_keepout.finisher import finish_line


def test_finish_line():
    info = {"before": (0, 5, 8), "after": (0, 2, 8), "added": 3, "routed_fail": 1,
            "batches": [{"n": 4}, {"n": 1}]}
    assert finish_line(info, 12.4) == "finisher: opens_in=5 paths=4 added=3 errors_out=8 s=12"


def test_finish_line_empty():
    assert finish_line({}, 0) == "finisher: opens_in=0 paths=0 added=0 errors_out=0 s=0"
