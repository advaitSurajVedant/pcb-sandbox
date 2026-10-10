"""placement-v2 (pcb-6ba): a hole pad blocks both sides; synthetic dump, no pcbnew."""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from router.place import placer  # noqa: E402

FIXED = [10.0, 4.0, 12.0, 6.0]


def _dump(free_side, fixed_side):
    """20x10 mm board; fixed SMD pad 2x2 at FIXED on fixed_side; one free part with a 2x2 hole pad."""
    box = [0.0, 0.0, 2.0, 2.0]
    var = [{"box": box, "src": "courtyard", "pads": [], "th": [box]} for _ in range(4)]
    free = {"uuid": "f", "ref": "F1", "side": free_side, "free": True, "x": 0.0, "y": 0.0, "rot0": 0.0, "var": var}
    fixed = {"uuid": "x", "ref": "X1", "side": fixed_side, "free": False, "x": 0.0, "y": 0.0, "rot0": 0.0,
             "box": FIXED, "src": "pads", "pads": [], "th": [], "cu": [FIXED]}
    return {"area": [[[0, 0], [20, 0], [20, 10], [0, 10]]], "keepouts": [], "parts": [free, fixed], "clr": 0.2}


def _clear(x, y):
    return x + 2.0 <= FIXED[0] or x >= FIXED[2] or y + 2.0 <= FIXED[1] or y >= FIXED[3]


def test_hole_pad_keeps_off_surface_pad_of_other_side():
    # pull the part toward the fixed pad: with the rule it still never overlaps it (other side), and no cell over it
    d = _dump(0, 1)
    d["parts"][1]["pads"] = [["N", 11.0, 5.0]]
    d["parts"][0]["var"] = [dict(v, pads=[["N", 1.0, 1.0]]) for v in d["parts"][0]["var"]]
    pl = placer.Placer(placer.Problem(d), 0.25, time.time() + 30)
    pl.construct(0)
    _, i, j = pl.pos[0]
    x, y = pl.corner(i, j)
    assert _clear(x, y)
    # and the same part with no hole pad is allowed over it (other side): proves the rule is what blocks
    d2 = _dump(0, 1)
    for v in d2["parts"][0]["var"]:
        v["th"] = []
    d2["parts"][0]["var"] = [dict(v, pads=[["N", 1.0, 1.0]]) for v in d2["parts"][0]["var"]]
    d2["parts"][1]["pads"] = [["N", 11.0, 5.0]]
    pl2 = placer.Placer(placer.Problem(d2), 0.25, time.time() + 30)
    pl2.construct(0)
    _, i, j = pl2.pos[0]
    x, y = pl2.corner(i, j)
    assert not _clear(x, y)
