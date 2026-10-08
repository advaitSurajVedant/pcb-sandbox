import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from router.fr_keepout import stub  # noqa: E402

REPORT = {"violations": [
    {"type": "starved_thermal",
     "description": "Thermal relief connection to zone incomplete (layer F.Cu; zone min spoke count 2; actual 1)",
     "items": [{"description": "Zone [GND] on F.Cu and B.Cu, priority 0", "pos": {"x": 1, "y": 2}},
               {"description": "PTH pad 6 [GND] of J1", "pos": {"x": 35.56, "y": 25.4}}]},
    {"type": "clearance", "description": "x", "items": []},
]}


def test_targets_pick_pads_only():
    assert stub.targets(REPORT) == [(35.56, 25.4, "F.Cu", "GND")]


def test_targets_empty():
    assert stub.targets({}) == []
