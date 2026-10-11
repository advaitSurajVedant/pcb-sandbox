"""placement-v5 (pcb-51tf): --copper-edge keeps free parts' pads at the board's copper-to-edge clearance.
Uses the stored place-v1 inputs and placement-v4 placed boards under runs/eval (skipped when absent)."""
import json
import re
import sys
import time
from pathlib import Path

import pytest

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
from eval import placement  # noqa: E402
from router.place import placer  # noqa: E402

V4 = R / "runs/eval/placement-v4-place-v1-p1/place-v1"
EDGE_BOARDS = ["kitspace_aquarius", "a123-battery-integration_BCM"]
ALL3 = EDGE_BOARDS + ["rgb-led_rgb-led-v2"]
EDGE = re.compile(r'"type": ?"copper_edge_clearance"')

pytestmark = pytest.mark.skipif(not (V4 / "kitspace_aquarius/placed.kicad_pcb").exists(), reason="stored v4 boards absent")


def _poss(path):
    out = {}
    for blk in re.split(r"\n\t\(footprint ", Path(path).read_text())[1:]:
        m = re.search(r"\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)", blk)
        u = re.search(r'\n\t\t\(uuid "([^"]+)"\)', blk)
        if m and u:
            out[u.group(1)] = (float(m.group(1)), float(m.group(2)), float(m.group(3) or 0) % 360)
    return out


def _run(b, tmp_path, edge):
    pl = V4 / b / "place"
    out = tmp_path / f"{b}-{int(edge)}.kicad_pcb"
    s = placer.place(str(pl / "input.kicad_pcb"), str(pl / "fixed.json"), str(out), 120.0, 1.0, 2.0, copper_edge=edge)
    assert s["ok"]
    return out, s, pl


def _edge_items(b, out, pl, tmp_path):
    rep = tmp_path / "drc.json"
    c = placement.check(pl / "input.kicad_pcb", out, pl / "fixed.json", keep_drc_json=rep)
    assert c["P0_ok"], c["reasons"]
    return len(EDGE.findall(rep.read_text()))


@pytest.mark.parametrize("b", ALL3)
def test_switch_off_equals_v4(b, tmp_path):
    out, s, _ = _run(b, tmp_path, False)
    a, c = _poss(V4 / b / "placed.kicad_pcb"), _poss(out)
    assert a.keys() == c.keys()
    assert all(max(abs(a[k][i] - c[k][i]) for i in range(3)) < 1e-4 for k in a)
    assert "edge_fallback" not in s


@pytest.mark.parametrize("b", EDGE_BOARDS)
def test_switch_on_has_no_edge_items_and_off_has(b, tmp_path):
    out_off, _, pl = _run(b, tmp_path, False)
    assert _edge_items(b, out_off, pl, tmp_path) > 0  # the test fails with the switch off
    out_on, s, _ = _run(b, tmp_path, True)
    assert _edge_items(b, out_on, pl, tmp_path) == 0
    assert s["edge_clr"] == pytest.approx(0.5)
    assert s["edge_fallback"] == 0


def _dump(box_w=2.0):
    """20x10 board, one free part with one 2x2 pad; no pcbnew."""
    box = [0.0, 0.0, box_w, 2.0]
    var = [{"box": box, "src": "courtyard", "pads": [], "th": [], "cu": [box]} for _ in range(4)]
    free = {"uuid": "f", "ref": "F1", "side": 0, "free": True, "x": 0.0, "y": 0.0, "rot0": 0.0, "var": var}
    return {"area": [[[0, 0], [20, 0], [20, 10], [0, 10]]], "keepouts": [], "parts": [free], "clr": 0.2}


def test_synthetic_pad_keeps_clearance_and_falls_back_when_no_room():
    d = _dump()
    pl = placer.Placer(placer.Problem(d, edge_clr=0.5), 0.25, time.time() + 30)
    pl.construct(0)
    _, i, j = pl.pos[0]
    x, y = pl.corner(i, j)
    assert x >= 0.5 - 1e-9 and y >= 0.5 - 1e-9 and x + 2 <= 19.5 + 1e-9 and y + 2 <= 9.5 + 1e-9
    # a part wider than the board allows with the clearance still gets a place (counted as a fallback)
    d2 = _dump(box_w=19.5)
    pl2 = placer.Placer(placer.Problem(d2, edge_clr=0.5), 0.25, time.time() + 30)
    pl2.construct(0)
    assert pl2.pos[0] is not None and pl2.edge_fb[0] is True
