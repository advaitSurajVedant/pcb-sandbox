"""Pad model with a drill offset (pcb-vzyj, after pcb-t83): the copper shape sits at hole + offset turned by the pad
angle (KiCad's PAD::ShapePos), not on the hole. Pure geometry: no KiCad run. The agreement with pcbnew on the suite's
21 offset pads is measured by runs/referee/pad-offset/cmp_pcbnew.py; these tests keep the behaviour.
Released with e7 (comms/rfc/2026-10-11-pad-model-drill-offset.md, option A). The last test is the canary of the
request's test c: offset_pad_foreign_track of eval/canaries and its control."""
from pathlib import Path

import pytest

from eval import geom, metrics, sexpr
from eval.canaries import make

BOARD = """(kicad_pcb (version 20241229) (generator "pcbnew")
  (net 0 "") (net 1 "A") (net 2 "B")
  (footprint "x" (layer "F.Cu") (at 100 50 90)
    (property "Reference" "U1")
    (pad "1" thru_hole rect (at 0 0 90) (size 12 10) (drill 3.8 (offset -2.5 0)) (layers "*.Cu" "*.Mask") (net 1 "A"))
    (pad "2" thru_hole oval (at 0 20 90) (size 3 1.5) (drill oval 1 0.8 (offset 0.89 0)) (layers "*.Cu") (net 1 "A"))
    (pad "3" thru_hole rect (at 0 40 90) (size 2 1) (drill 0.8) (layers "*.Cu") (net 1 "A")))
  (segment (start 100 62) (end 100 57.5) (width 0.25) (layer "F.Cu") (net 2) (uuid "on-copper"))
  (segment (start 100 40) (end 100 45) (width 0.25) (layer "F.Cu") (net 2) (uuid "beside-copper"))
)"""


def _pads():
    return {p.number: p for p in geom.pads(sexpr.parse(BOARD))}


def test_patched_model_is_loaded():
    assert hasattr(geom.Pad, "centre"), geom.__file__


def test_offset_is_read_and_hole_stays():
    p = _pads()
    assert (p["1"].x, p["1"].y) == pytest.approx((100.0, 50.0))  # the hole: _hpwl and canaries keep using it
    assert (p["1"].ox, p["1"].oy) == (-2.5, 0.0)
    assert (p["2"].ox, p["2"].oy) == (0.89, 0.0)  # (drill oval w h (offset ...))
    assert (p["3"].ox, p["3"].oy) == (0.0, 0.0)
    assert p["3"].centre() == (p["3"].x, p["3"].y)  # exactly the hole: boards without offsets score as before


def test_copper_centre_turns_with_the_pad():
    p = _pads()
    assert p["1"].centre() == pytest.approx((100.0, 52.5))  # PWRmeter U1.2's case: angle 90, offset (-2.5, 0)
    assert p["2"].centre() == pytest.approx((120.0, 49.11))
    for a, ox, oy, want in ((0, 1, 0, (11, 20)), (0, 0, 1, (10, 21)), (90, 1, 0, (10, 19)), (90, 0, 1, (11, 20)),
                            (180, 1, 0, (9, 20)), (270, 1, 0, (10, 21))):
        assert geom.Pad("R", "1", "n", 10.0, 20.0, float(a), "rect", 2.0, 1.0, [], ox, oy).centre() == \
            pytest.approx(want), (a, ox, oy)


def test_contains_follows_the_copper():
    p = _pads()
    assert p["1"].contains(100.0, 57.5)       # copper there; a hole-centred box ends at y 56
    assert not p["1"].contains(100.0, 45.0)   # no copper there; a hole-centred box starts at y 44
    assert p["1"].contains(100.0, 50.0)       # the hole is inside the copper
    assert not p["1"].contains(105.5, 52.5)
    assert p["2"].contains(120.0, 47.8) and not p["2"].contains(120.0, 51.2)  # oval, moved by -.89 in y
    assert p["3"].contains(140.0, 50.9) and not p["3"].contains(140.6, 50.0)  # no offset: unchanged


def test_own_checks_flags_the_real_copper_only():
    own = [o for o in metrics.own_checks(sexpr.parse(BOARD)) if o["type"] == "eval_net_mismatch"]
    assert [(o["uuid"], o.get("pad")) for o in own] == [("on-copper", "U1.1")]


def _net_mismatches(tree):
    return [(o["uuid"], o.get("pad")) for o in metrics.own_checks(tree) if o["type"] == "eval_net_mismatch"]


def test_canary_track_is_named_with_the_offset_pad(tmp_path, monkeypatch):
    """Canary offset_pad_foreign_track (eval/canaries/expected.json; test c of the request): its one added track is
    named with the offset pad, its control has no such flag, and a box centred on the hole (the model before e7)
    does not see the track: without the offset in the model the canary is missed."""
    cases = {c["name"]: c for c in make.build(tmp_path / "canaries")}
    bad = sexpr.parse_file(Path(cases["offset_pad_foreign_track"]["routed"]))
    good = sexpr.parse_file(Path(cases["control_offset_pad"]["routed"]))
    off = [p for p in geom.pads(bad) if (p.ox, p.oy) != (0.0, 0.0)]
    assert len(off) == 1 and len([p for p in geom.pads(good) if (p.ox, p.oy) != (0.0, 0.0)]) == 1
    added = {geom.uuid_of(c) for c in geom.copper(bad)} - {geom.uuid_of(c) for c in geom.copper(good)}
    assert len(added) == 1
    assert _net_mismatches(good) == []
    assert _net_mismatches(bad) == [(added.pop(), f"{off[0].ref}.{off[0].number}")]
    monkeypatch.setattr(geom.Pad, "centre", lambda self: (self.x, self.y))
    assert _net_mismatches(bad) == []
