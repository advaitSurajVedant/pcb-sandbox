from router.fr_keepout.budget_fast import parse_cpus


def test_parse_cpus():
    assert parse_cpus("0-2,5") == {0, 1, 2, 5}


def test_unknown_argument_refused():
    import pytest
    from router.fr_keepout.budget_fast import parse_args
    with pytest.raises(SystemExit) as e:
        parse_args(["o.jsonl", "--boards", "a", "--bogus", "1"])
    assert e.value.code == 2


def test_fr_version_option():
    import pytest
    from router.fr_keepout.budget_fast import parse_args
    assert parse_args(["o.jsonl"]).fr_version is None
    assert parse_args(["o.jsonl", "--fr-version", "2.5.0"]).fr_version == "2.5.0"
    assert parse_args(["o.jsonl", "--extra", "--grid-ripup --ripup-reserve 90"]).extra == "--grid-ripup --ripup-reserve 90"
    with pytest.raises(SystemExit):
        parse_args(["o.jsonl", "--fr-version", "9.9"])
