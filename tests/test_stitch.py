import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from router.fr_keepout import stitch  # noqa: E402

REPORT = {"unconnected_items": [
    {"items": [{"description": "Zone [GND] on B.Cu, priority 0"}, {"description": "Zone [GND] on F.Cu, priority 0"}]},
    {"items": [{"description": "Zone [GND] on B.Cu, priority 0"}, {"description": "PTH pad 1 [GND] of J1"}]},
    {"items": [{"description": "Zone [GND] on B.Cu, priority 0"}, {"description": "Zone [VDD] on F.Cu, priority 0"}]},
]}

ZONES = """
	(zone
		(net 1)
		(net_name "GND")
		(filled_polygon
			(layer "F.Cu")
			(pts
				(xy 0 0) (xy 10 0) (xy 10 10) (xy 0 10)
			)
		)
	)
	(zone
		(net 1)
		(net_name "GND")
		(filled_polygon
			(layer "B.Cu")
			(pts
				(xy 5 5) (xy 20 5) (xy 20 20) (xy 5 20)
			)
		)
	)
"""


def test_zone_pairs_only_same_net_zone_pairs():
    assert stitch.zone_pairs(REPORT) == [("GND", "B.Cu", "F.Cu")]


def test_candidate_inside_both_fills_with_margin():
    f = stitch.fills(ZONES)["GND"]
    (x, y, r), = stitch.candidates(f, 0.55, [])
    assert 5.55 <= x <= 9.45 and 5.55 <= y <= 9.45 and r > 1.9


def test_candidate_avoids_present_via():
    f = stitch.fills(ZONES)["GND"]
    assert stitch.candidates(f, 0.55, [(7.5, 7.5)]) == []


def test_keep_via_rejects_added_error_or_no_gain():
    assert stitch.keep_via((0, 2, 0), (0, 1, 0))
    assert not stitch.keep_via((0, 2, 0), (0, 1, 1))      # via adds an error
    assert not stitch.keep_via((0, 2, 0), (1, 1, 0))      # via adds a short
    assert not stitch.keep_via((0, 2, 0), (0, 2, 0))      # no gain
    assert not stitch.keep_via((0, 2, 0), (0, 10 ** 9, 0))  # starved-thermal reject score


def test_via_spec_prefers_existing():
    t = '(via\n\t\t(at 1 2)\n\t\t(size 0.6)\n\t\t(drill 0.3)\n\t\t(layers "F.Cu" "B.Cu")'
    assert stitch.via_spec(t, {}) == (0.6, 0.3)
    assert stitch.via_spec("", {"min_via_diameter": 1.0}) == (1.0, 0.5)
