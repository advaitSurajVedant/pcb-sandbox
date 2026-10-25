from eval.baselines import freerouting as base
from router.fr_keepout import e105


def test_longer_job_and_reserve(monkeypatch):
    left, job = e105.plan(4956, 100)
    assert job > base.plan(4956, 100)[1] + 500
    assert abs(job - (4956 - 100 - 0.205 * 4956)) < 2
    assert left > job


def test_floor_and_tiny(monkeypatch):
    assert e105.reserve_s(600) == 300.0
    assert e105.plan(300, 100)[1] < 5


def test_flag(monkeypatch):
    monkeypatch.delenv("PCB_E105_FR_TIME", raising=False)
    assert not e105.enabled()
    monkeypatch.setenv("PCB_E105_FR_TIME", "1")
    assert e105.enabled()
