import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "router/fr_keepout"))
import e204_vias as V


def test_wires_nets_union_blockers():
    n = V.wires_nets("pcbench__karabas-nano_karabas-nano-revB")
    assert "/D7" in n and "/D6" in n and n == sorted(set(n))
    assert "pcbench__karabas-nano_karabas-nano-revB" in V.FIX
