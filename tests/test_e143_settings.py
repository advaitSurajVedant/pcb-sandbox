import importlib
from pathlib import Path

from eval import sexpr

IN = Path.home() / "pcb-data/pcbench/OpenHardwareExG_Shield_OpenHardwareExG_Shield/unrouted.kicad_pcb"


def _load(monkeypatch, **env):
    for k in ("PCB_E143_VIA", "PCB_E143_DIR", "PCB_E143_PLANES"):
        monkeypatch.delenv(k, raising=False)
    for k, v in env.items():
        monkeypatch.setenv(k, v)
    from router.fr_keepout import e143_settings
    return importlib.reload(e143_settings)


def test_off_adds_nothing(monkeypatch, tmp_path):
    m = _load(monkeypatch)
    assert not m.enabled()
    assert m.args(tmp_path, "", None) == []
    assert list(tmp_path.iterdir()) == []


def test_planes_by_layer_type(monkeypatch):
    m = _load(monkeypatch)
    if not IN.exists():
        return
    t = sexpr.parse(IN.read_text())
    t = t[0] if isinstance(t[0], list) else t
    assert m.plane_positions(t) == [1, 2]
    assert m.plane_positions.rule == "layer_type"
