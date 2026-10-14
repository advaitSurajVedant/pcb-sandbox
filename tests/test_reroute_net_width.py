"""pcb-qckl: --reroute-net-width switch (default off) of the fr_keepout reroute pass (fr-keepout-v25)."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router.fr_keepout import keepout, reroute  # noqa: E402

MN = ROOT / "router/fr_keepout/__main__.py"
DSN = """(pcb x (resolution um 10)
  (network
    (class kicad_default "N1" "N 2" (circuit (use_via V)) (rule (width 254) (clearance 200)))
    (class thin NT (rule (width 190))))
)"""
SES = """(session x (routes (resolution um 10) (network_out
 (net N1 (wire (path F.Cu 2498 0 0 10 0)) (wire (path F.Cu 2540 0 0 0 5)))
 (net "N 2" (wire (path B.Cu 2000 0 0 1 1)))
 (net NT (wire (path F.Cu 1906 0 0 1 1)))
 (net OTHER (wire (path F.Cu 100 0 0 1 1)))
)))"""


def test_default_off():
    assert reroute.NET_WIDTH is False
    assert '"--reroute-net-width"' in MN.read_text()
    src = (ROOT / "router/fr_keepout/reroute.py").read_text()
    assert "if NET_WIDTH:" in src


def test_class_widths():
    assert keepout.dsn_class_widths(DSN) == pytest.approx({"N1": 0.254, "N 2": 0.254, "NT": 0.19})


def test_widen():
    txt, n = keepout.widen_ses_to_class(SES, DSN)
    assert n == 2  # N1's 2498 and N 2's 2000; NT's 1906 is not narrower than 190 um
    assert "2498" not in txt and "(path F.Cu 100 " in txt
