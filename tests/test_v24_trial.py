"""pcb-rk3p: v24 trial script, pure parts."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import v24_trial as vt  # noqa: E402


def test_boards_and_sides():
    assert len(vt.BOARDS) == 9
    assert vt.SIDES == {"off": [], "on": ["--grid-net-width"]}


def test_prune_keeps_vias_and_uses_net_then_star():
    src = (ROOT / "scripts/v24_prune.py").read_text()
    assert "PCB_VIA" in src and 'th.get(t.GetNetname(), th.get("*", 0.0))' in src
