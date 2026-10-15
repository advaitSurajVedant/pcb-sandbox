"""pcb-ffau (placement-v8): slot swap uncrosses two same-footprint parts; off by default. Synthetic dump."""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from router.place import placer  # noqa: E402


def _fixed(uuid, ref, x, y, net):
    return {"uuid": uuid, "ref": ref, "side": 0, "free": False, "x": x, "y": y, "rot0": 0.0,
            "box": [x, y, x + 1.0, y + 1.0], "src": "courtyard", "th": [], "cu": [],
            "pads": [[net, x + 0.5, y + 0.5]]}


def _free(uuid, ref, net):
    box = [0.0, 0.0, 1.0, 1.0]
    var = [{"box": box, "src": "courtyard", "pads": [[net, 0.5, 0.5]], "th": []} for _ in range(4)]
    return {"uuid": uuid, "ref": ref, "side": 0, "free": True, "x": 0.0, "y": 0.0, "rot0": 0.0, "var": var}


def _dump():
    parts = [_fixed("f1", "U1", 50.0, 30.0, "X"), _fixed("f2", "U2", 10.0, 30.0, "Y"),
             _free("s", "R1", "X"), _free("t", "R2", "Y")]
    return {"area": [[[0, 0], [60, 0], [60, 40], [0, 40]]], "keepouts": [], "parts": parts, "clr": 0.2}


def _set(pl, k, pos):
    pl._add(k, pl.pos[k], -1)
    pl.pos[k] = pos
    pl._add(k, pos, 1)


def _crossed(pl):
    a = pl._abs_pads(0, pl.pos[0])["X"][0]
    b = pl._abs_pads(1, pl.pos[1])["Y"][0]
    lines = [(a, (50.5, 30.5)), (b, (10.5, 30.5))]
    return pl.crossings(lines)


def _mk():
    pr = placer.Problem(_dump(), 0.0)
    pl = placer.Placer(pr, 0.25, time.time() + 60)
    pl.construct(0)
    _set(pl, 0, (0, 40, 40))   # R1 at left, but its net goes right
    _set(pl, 1, (0, 200, 40))  # R2 at right, but its net goes left
    return pl


def test_swap_uncrosses():
    pl = _mk()
    assert _crossed(pl) == 1
    assert pl.slot_swap() == 1
    assert _crossed(pl) == 0
    assert pl.pos[0] == (0, 200, 40) and pl.pos[1] == (0, 40, 40)


def test_swap_off_by_default(tmp_path):
    import inspect
    assert inspect.signature(placer.place).parameters["slot_swap"].default is False
