from router.fr_keepout import ceil_split as c
from eval.baselines import freerouting as fr


def test_predicate():
    on = {"PCB_CEIL_SPLIT": "1"}
    assert c.enabled(9872.0, on)
    assert not c.enabled(3674.0, on)      # karabas-nano budget: untouched
    assert not c.enabled(7999.0, on)
    assert not c.enabled(9872.0, {})      # default off


def test_numbers_at_ref_budget():
    b = 9872.0
    base_job = fr.plan(b, 0.0)[1]
    job = c.fr_job_s(b, base_job)
    assert 5890 <= job <= 5900 and job < base_job
    assert abs(c.REROUTE_SHARE * b - 531) < 1
    r = c.e190_reserve_s(b, base_job)
    assert r > 600 + 531 + 500
    assert abs(c.fallback_cap_s(b) - 977) < 1


def test_job_never_raised():
    assert c.fr_job_s(9872.0, 4000) == 4000
