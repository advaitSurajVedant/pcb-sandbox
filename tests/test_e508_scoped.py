"""E508: the scoped rules fire only where the ring check fires; else the DSN is returned unchanged."""
from pathlib import Path

import pytest

from eval import sexpr
from router.fr_keepout import rules

ROOT = Path.home() / "pcb-data" / "pcbench"
B = {"p8000": "P8000_WDC_Emulator_P8000_WDC_Emulator", "exg": "OpenHardwareExG_Shield_OpenHardwareExG_Shield",
     "hex": "4_digit_hex_display_4_digit_display", "logic": "74Logic_SA_ADC_SA-ADC"}


def run(key):
    d = ROOT / B[key]
    if not (d / "unrouted.kicad_pcb").exists():
        pytest.skip("board missing")
    dsn = (d / "unrouted.dsn").read_text()
    return dsn, rules.e508_scoped(dsn, sexpr.parse_file(d / "unrouted.kicad_pcb"))


@pytest.mark.parametrize("key", ["hex", "logic"])
def test_not_flagged_identical(key):
    dsn, (out, info) = run(key)
    assert info["fired"] is False and out == dsn


@pytest.mark.parametrize("key", ["exg", "p8000"])
def test_flagged_rings(key):
    dsn, (out, info) = run(key)
    assert info["fired"] is True and out != dsn and info["margin_mm"] == 0.005
