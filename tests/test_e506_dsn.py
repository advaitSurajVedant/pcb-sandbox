"""E506: scoped pad-local rings + margin. P8000 (slots) and ExG (0.77 pads) get rings; the two canaries get none."""
from pathlib import Path

import pytest

from eval import sexpr
from router.fr_keepout import rules

ROOT = Path.home() / "pcb-data" / "pcbench"
B = {"p8000": "P8000_WDC_Emulator_P8000_WDC_Emulator", "exg": "OpenHardwareExG_Shield_OpenHardwareExG_Shield",
     "hex": "4_digit_hex_display_4_digit_display", "logic": "74Logic_SA_ADC_SA-ADC"}


def rings(key):
    d = ROOT / B[key]
    pcb = d / "unrouted.kicad_pcb"
    if not pcb.exists():
        pytest.skip("board missing")
    tree = sexpr.parse_file(pcb)
    dsn = (d / "unrouted.dsn").read_text()
    items, info = rules.pad_clearance_items(tree, rules.default_clearance_um(dsn), {"F.Cu": "F.Cu", "B.Cu": "B.Cu"}, 300.0)
    return info["pads_with_local_clearance"], len(items)


def test_rings():
    assert rings("p8000")[1] >= 5
    assert rings("exg")[1] >= 1
    assert rings("hex")[1] == 0
    assert rings("logic")[1] == 0


def test_margin():
    t = "(rule (width 254) (clearance 203.2) (clearance 50.8 (type smd_smd)))"
    assert rules.margin_dsn(t, 0.005) == "(rule (width 254) (clearance 208.2) (clearance 55.8 (type smd_smd)))"
