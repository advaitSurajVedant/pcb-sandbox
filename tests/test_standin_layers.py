"""E313: stand-in pads take the DSN's own layer names (P8000: Front/Back), never F.Cu/B.Cu."""
import re
from pathlib import Path

import pytest

from router.fr_keepout import lane_ribbon, ribbon_standin

R = Path(__file__).resolve().parents[1] / "runs/builder"
DSNS = [R / "e313/L/fr-work/board.dsn", R / "e142/tab-Aleste-520EX_aleste/board.dsn",
        R / "e142/dry-karabas-nano_karabas-nano-revA/board.dsn"]


def _check(text):
    decl = set(ribbon_standin.dsn_layers(BASE))
    found = re.findall(r"\(padstack (RibStand_\S+)\s*\(shape \(circle (\S+)", text)
    found = found[:len(found) - len(re.findall(r"\(padstack (RibStand_\S+)\s*\(shape \(circle (\S+)", BASE)):]
    assert found
    for name, lay in found:
        assert lay in decl, (name, lay, decl)


BASE = ""


@pytest.mark.parametrize("p", DSNS)
def test_layers(p):
    global BASE
    if not p.exists():
        pytest.skip("no dsn")
    text = BASE = p.read_text()
    f, b = ribbon_standin.dsn_layers(text)
    assert f != b and "(layer %s" % f in text and "(layer %s" % b in text
    sts = [dict(w=0.2, layer="F", net="x", pin="x-1", x=1.0, y=1.0),
           dict(w=0.2, layer="B", net="x", pin="x-2", x=2.0, y=2.0)]
    out, _ = ribbon_standin.apply(text, sts)
    _check(out)
    good = [dict(k=1, w=0.2, layer="F.Cu", eps=[(1, 1), (2, 2), (3, 3)]),
            dict(k=2, w=0.2, layer="B.Cu", eps=[(1, 1), (2, 2), (3, 3)])]
    lib, _plc = lane_ribbon._pads_k(good, text)
    _check(lib)
    assert ribbon_standin.dsn_layer(text, "F.Cu") == f and ribbon_standin.dsn_layer(text, "B.Cu") == b
