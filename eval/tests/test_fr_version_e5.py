"""e5: the Freerouting adapter's version option (2.4.1 default, 2.5.0 on request) and its job and fanout timeouts."""
import json
import stat
from pathlib import Path

import pytest

from eval.baselines import freerouting
from eval.suites import build
from eval.tests.test_suites import BOARD

BASELINES = Path(freerouting.__file__).resolve().parent
FR250 = Path.home() / "opt" / "freerouting" / "candidates" / "freerouting-2.5.0-linux-x64" / "bin" / "freerouting"


def test_version_argument_beats_environment_beats_default(monkeypatch):
    monkeypatch.delenv("PCB_FREEROUTING_VERSION", raising=False)
    assert freerouting.version() == freerouting.DEFAULT_VERSION == "2.4.1"
    monkeypatch.setenv("PCB_FREEROUTING_VERSION", "2.5.0")
    assert freerouting.version() == "2.5.0"
    assert freerouting.version("2.4.1") == "2.4.1"
    with pytest.raises(ValueError):
        freerouting.version("2.6.0")


def test_job_and_fanout_timeouts_stay_under_the_budget():
    for budget in (60, 300):
        hard, job = freerouting.plan(budget, 1)
        hms = freerouting._hms(job)
        plain = freerouting.command(Path("b.dsn"), Path("b.ses"), job)
        assert f"--router.job_timeout={hms}" in plain and not any("fanout" in x for x in plain)  # e4 command
        cmd = freerouting.command(Path("b.dsn"), Path("b.ses"), job, fanout_timeout=True)
        assert cmd == plain + [f"--router.fanout.timeout={hms}"]
        assert 0 < job < hard < budget < 301
    assert cmd[cmd.index("-mt") + 1] == "1"


def test_specs_pin_their_version_and_differ_only_there():
    a = json.loads((BASELINES / "freerouting.json").read_text())
    b = json.loads((BASELINES / "freerouting-2.5.0.json").read_text())
    assert a["id"] == "freerouting-2.4.1" and b["id"] == "freerouting-2.5.0"
    va = a["command"][a["command"].index("--fr-version") + 1]
    vb = b["command"][b["command"].index("--fr-version") + 1]
    assert (va, vb) == ("2.4.1", "2.5.0")
    assert [x for x in a["command"] if x != va] == [x for x in b["command"] if x != vb]


def _fake_freerouting(tmp_path, says: str) -> Path:
    """A stand-in for tools/freerouting: logs a version line and the pinned environment, writes no session."""
    fake = tmp_path / "fake-freerouting"
    fake.write_text("#!/bin/sh\n"
                    f"echo 'INFO   Freerouting v{says} (build-date: test)'\n"
                    "echo \"pinned=$PCB_FREEROUTING_VERSION override=${PCB_FREEROUTING:-none}\"\n")
    fake.chmod(fake.stat().st_mode | stat.S_IXUSR)
    return fake


def test_the_version_is_pinned_and_a_wrong_one_fails_closed(tmp_path, monkeypatch):
    build.make_case(BOARD, tmp_path / "c")
    inp = tmp_path / "c" / "input.kicad_pcb"
    monkeypatch.setenv("PCB_FREEROUTING_VERSION", "2.5.0")      # must not leak past --fr-version
    monkeypatch.setenv("PCB_FREEROUTING", "java -jar elsewhere.jar")
    monkeypatch.setattr(freerouting, "FREEROUTING", _fake_freerouting(tmp_path, "2.4.1"))
    out = tmp_path / "ok" / "routed.kicad_pcb"
    out.parent.mkdir()
    info = freerouting.route(inp, out, budget_s=120, fr_version="2.4.1")
    log = (out.parent / "fr-work" / "freerouting.log").read_text()
    assert "pinned=2.4.1 override=none" in log
    assert info["freerouting_version_seen"] == "2.4.1" and info["baseline"] == "freerouting-2.4.1"
    assert info["output"].startswith("unrouted")                 # the fake writes no session
    monkeypatch.setattr(freerouting, "FREEROUTING", _fake_freerouting(tmp_path, "2.5.0"))
    bad = tmp_path / "bad" / "routed.kicad_pcb"
    bad.parent.mkdir()
    with pytest.raises(RuntimeError, match="asked for Freerouting 2.4.1"):
        freerouting.route(inp, bad, budget_s=120, fr_version="2.4.1")
    assert not bad.exists()


@pytest.mark.skipif(not FR250.exists(), reason="Freerouting 2.5.0 not installed")
def test_freerouting_250_routes_the_fixture(tmp_path):
    build.make_case(BOARD, tmp_path / "c")
    out = tmp_path / "o" / "routed.kicad_pcb"
    out.parent.mkdir()
    info = freerouting.route(tmp_path / "c" / "input.kicad_pcb", out, budget_s=120, fr_version="2.5.0",
                             fanout_timeout=True)
    assert info["freerouting_version_seen"] == "2.5.0" and info["output"] == "routed"
    assert info["fr_final"]["unrouted"] == 0 and info["fanout_timeout_s"] == info["job_timeout_s"]