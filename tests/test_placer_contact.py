"""placement-v6 (pcb-3cxy): --copper-contact keeps free parts' copper off netless copper-layer items.
Uses the stored place-v2 inputs and placement-v4 placed boards under runs/eval (skipped when absent)."""
import json
import re
import sys
from pathlib import Path

import pytest

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
from eval import placement  # noqa: E402
from router.place import placer  # noqa: E402

V4 = R / "runs/eval/placement-v4-place-v2-e7-r2/place-v2"
TARGETS = ["clock_cb2", "NavigationThing_NavigationThing", "LED_port-status_LED_port-status"]
CONTROLS = ["ESP07-Breakout_ESP07-Breakout", "fan_controller_fan_controller"]

pytestmark = pytest.mark.skipif(not (V4 / "clock_cb2/placed.kicad_pcb").exists(), reason="stored v4 boards absent")


def _poss(path):
    out = {}
    for blk in re.split(r"\n\t\(footprint ", Path(path).read_text())[1:]:
        m = re.search(r"\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)", blk)
        u = re.search(r'\n\t\t\(uuid "([^"]+)"\)', blk)
        if m and u:
            out[u.group(1)] = (float(m.group(1)), float(m.group(2)), float(m.group(3) or 0) % 360)
    return out


def _run(b, tmp_path, on):
    pl = V4 / b / "place"
    out = tmp_path / f"{b}-{int(on)}.kicad_pcb"
    s = placer.place(str(pl / "input.kicad_pcb"), str(pl / "fixed.json"), str(out), 120.0, 1.0, 2.0, copper_contact=on)
    assert s["ok"]
    return out, s, pl


def _drc(out, pl, tmp_path):
    rep = tmp_path / "drc.json"
    c = placement.check(pl / "input.kicad_pcb", out, pl / "fixed.json", keep_drc_json=rep)
    assert c["P0_ok"], c["reasons"]
    v = json.loads(rep.read_text())["violations"]
    return [x for x in v if any("<no net>" in i.get("description", "") for i in x.get("items", []))], v


@pytest.mark.parametrize("b", TARGETS + CONTROLS)
def test_switch_off_equals_v4(b, tmp_path):
    out, s, _ = _run(b, tmp_path, False)
    a, c = _poss(V4 / b / "placed.kicad_pcb"), _poss(out)
    assert a.keys() == c.keys()
    assert all(max(abs(a[k][i] - c[k][i]) for i in range(3)) < 1e-4 for k in a)
    assert "contact_fallback" not in s


def test_clock_cb2_shorts_only_with_switch_off(tmp_path):
    off, _, pl = _run("clock_cb2", tmp_path, False)
    nl, v = _drc(off, pl, tmp_path)
    assert sum(1 for x in v if x["type"] == "shorting_items") == 5  # the test fails with the switch off
    on, s, _ = _run("clock_cb2", tmp_path, True)
    nl, v = _drc(on, pl, tmp_path)
    assert sum(1 for x in v if x["type"] == "shorting_items") == 0
    assert s["contact_fallback"] == 0


def test_navigationthing_text_clearance_only_with_switch_off(tmp_path):
    b = "NavigationThing_NavigationThing"
    off, _, pl = _run(b, tmp_path, False)
    _, v = _drc(off, pl, tmp_path)
    assert sum(1 for x in v if x["type"] == "clearance") == 3  # fails with the switch off
    on, _, _ = _run(b, tmp_path, True)
    _, v = _drc(on, pl, tmp_path)
    assert sum(1 for x in v if x["type"] == "clearance") == 0
