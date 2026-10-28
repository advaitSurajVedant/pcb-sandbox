import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from router.fr_keepout import __main__ as m  # noqa: E402
from router.fr_keepout import last_pass  # noqa: E402


def _stub(monkeypatch, tmp_path):
    out = tmp_path / "o.kicad_pcb"
    out.write_text("x")
    monkeypatch.setattr(m, "_route_v40", lambda inp, o, b, s=0: dict(v40=1))
    for k in ("PCB_E161", "PCB_WITH_RULES", "PCB_E181_PLAN_ONLY", "PCB_E155", "PCB_E136"):
        monkeypatch.delenv(k, raising=False)
    return out


def _boom(*a, **k):
    raise AssertionError("ran")


def test_switch_off_leaves_v40_unchanged(monkeypatch, tmp_path):
    out = _stub(monkeypatch, tmp_path)
    monkeypatch.delenv("PCB_E190", raising=False)
    monkeypatch.setattr(last_pass, "last_pass", _boom)
    assert m.route(tmp_path / "i.kicad_pcb", out, 100.0) == dict(v40=1)
    assert out.read_text() == "x"


def test_switch_on_runs_last_stage(monkeypatch, tmp_path):
    out = _stub(monkeypatch, tmp_path)
    monkeypatch.setenv("PCB_E190", "1")
    monkeypatch.setattr(last_pass, "last_pass", lambda o, i, d, extra_args=None: dict(kept=2))
    assert m.route(tmp_path / "i.kicad_pcb", out, 100.0)["e190"] == dict(kept=2)


def test_reserve_cuts_pour_only_when_on(monkeypatch, tmp_path):
    out = _stub(monkeypatch, tmp_path)
    monkeypatch.setattr(last_pass, "last_pass", lambda o, i, d, extra_args=None: {})
    monkeypatch.delenv("PCB_E190", raising=False)
    m.route(tmp_path / "i.kicad_pcb", out, 1000.0)
    assert m._E190_RESERVE_S == 0.0
    monkeypatch.setenv("PCB_E190", "1")
    m.route(tmp_path / "i.kicad_pcb", out, 1000.0)
    assert m._E190_RESERVE_S == 60.0
    m.route(tmp_path / "i.kicad_pcb", out, 20000.0)
    assert m._E190_RESERVE_S == 600.0
