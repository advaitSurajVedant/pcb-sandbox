import json, sys
from pathlib import Path
import pytest
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router.fr_keepout import trunk_cut as tc


def test_pads_by_net_without_pcbnew_import():
    import subprocess
    d = ROOT / "data/trunks"
    plans = sorted(d.glob("c82febb9497cd46e.json"))
    if not plans:
        pytest.skip("no stored plan")
    from router import e335_lay_search as e5
    _, inp = e5.board_paths("karabas-nano_karabas-nano-revB")
    pads = tc.pads_by_net(inp)
    assert len(pads) > 20
    plan = json.load(open(plans[0]))
    runs, order = tc.rank(plan, inp)
    assert runs and runs[order[0]]['cross'] >= 0
