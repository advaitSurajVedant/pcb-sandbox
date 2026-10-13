"""pcb-rk3p: --grid-net-width switch (default off) of the fr_keepout grid fallback (fr-keepout-v24)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router.fr_keepout import fallback  # noqa: E402

GR = ROOT / "router/fr_keepout/gridroute.py"
MN = ROOT / "router/fr_keepout/__main__.py"


def test_default_off_command_line_identical():
    assert fallback.GRID_NET_WIDTH is False and fallback.GRID_RULES is False
    assert fallback.grid_extra_args() == []


def test_switches_combine_in_order(monkeypatch):
    monkeypatch.setattr(fallback, "GRID_RULES", True)
    assert fallback.grid_extra_args() == ["grid-rules"]
    monkeypatch.setattr(fallback, "GRID_NET_WIDTH", True)
    assert fallback.grid_extra_args() == ["grid-rules", "grid-net-width"]
    monkeypatch.setattr(fallback, "GRID_RULES", False)
    assert fallback.grid_extra_args() == ["grid-net-width"]


def test_main_flag_and_gridroute_lookup_by_name():
    assert '"--grid-net-width"' in MN.read_text()
    src = GR.read_text()
    assert '"grid-net-width" in sys.argv[10:]' in src and '"grid-rules" in sys.argv[10:]' in src
    assert "GetEffectiveNetClass(netname)" in src
