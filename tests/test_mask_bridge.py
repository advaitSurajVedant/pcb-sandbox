import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from router.fr_keepout import legalize  # noqa: E402


def _report():
    return {"violations": [{"type": "solder_mask_bridge", "description": "Rear solder mask aperture bridges items",
                            "items": [{"uuid": "g", "pos": {"x": 10.0, "y": 20.0}},
                                      {"uuid": "t", "pos": {"x": 11.0, "y": 20.0}}]}]}


def test_mask_bridge_deletes_only_routed_and_makes_spot():
    out, spots = legalize.mask_offenders(_report(), {"t"})
    assert out == {"t"}
    assert spots == [{"layer": "B.Cu", "box": (8.5, 18.5, 11.5, 21.5)}]


def test_mask_bridge_input_only_is_ignored():
    assert legalize.mask_offenders(_report(), set()) == (set(), [])
