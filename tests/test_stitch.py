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


def test_batch_keep_decision():
    assert stitch.batch_keep((0, 10, 5), (0, 7, 5))
    assert not stitch.batch_keep((0, 10, 5), (0, 10, 5))   # no gain
    assert not stitch.batch_keep((0, 10, 5), (1, 3, 5))    # a new short
    assert not stitch.batch_keep((0, 10, 5), (0, 3, 6))    # a new error


def test_pad_zone_pairs_pth_only():
    rep = {"unconnected_items": [
        {"items": [{"description": "PTH pad 4 [GND] of U1", "pos": {"x": 1.0, "y": 2.0}},
                   {"description": "Zone [GND] on bottom_copper, priority 0"}]},
        {"items": [{"description": "SMD pad 1 [GND] of U1", "pos": {"x": 1.0, "y": 2.0}},
                   {"description": "Zone [GND] on bottom_copper, priority 0"}]},
        {"items": [{"description": "PTH pad 4 [VDD] of U1", "pos": {"x": 1.0, "y": 2.0}},
                   {"description": "Zone [GND] on bottom_copper, priority 0"}]},
    ]}
    assert stitch.pad_zone_pairs(rep) == [{"net": "GND", "pad": (1.0, 2.0), "layer": "B.Cu", "zone": None}]


def test_pad_track_reaches_into_fill_only_within_reach():
    from shapely.geometry import box
    f = {"B.Cu": [box(10, 0, 20, 10)]}
    q = stitch.pad_track(f, "B.Cu", (8.0, 5.0), 0.25)
    assert q is not None and 10.2 < q[0] < 10.6 and abs(q[1] - 5.0) < 1e-6
    assert stitch.pad_track(f, "B.Cu", (0.0, 5.0), 0.25) is None      # beyond PAD_REACH
    assert stitch.pad_track(f, "B.Cu", (15.0, 5.0), 0.25) is None     # already inside the fill


def test_drop_removes_named_items_only():
    t = '(kicad_pcb\n\t(via\n\t\t(at 1 1)\n\t\t(uuid "a")\n\t)\n\t(segment\n\t\t(start 0 0)\n\t\t(uuid "b")\n\t)\n)\n'
    r = stitch._drop(t, {"a"})
    assert '"a"' not in r and '"b"' in r
