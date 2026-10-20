from router.fr_keepout.budget_fast import parse_cpus


def test_parse_cpus():
    assert parse_cpus("0-2,5") == {0, 1, 2, 5}
