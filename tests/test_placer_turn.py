"""pcb-0lqp step 2: the turn rule picks the variant whose shared-pad lines do not cross. Synthetic dump."""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from router.place import placer  # noqa: E402


def _dump():
    nets = ["N0", "N1", "N2", "N3"]
    fixed = {"uuid": "x", "ref": "U1", "side": 0, "free": False, "x": 40.0, "y": 18.0, "rot0": 0.0,
             "box": [40.0, 18.0, 44.0, 20.0], "src": "courtyard", "th": [], "cu": [],
             "pads": [[n, 40.2 + 0.4 * i, 18.2] for i, n in enumerate(nets)]}
    straight = [["N0", 0.2, 0.2], ["N1", 0.6, 0.2], ["N2", 1.0, 0.2]]
    crossed = [["N2", 0.2, 0.2], ["N1", 0.6, 0.2], ["N0", 1.0, 0.2]]
    box = [0.0, 0.0, 1.4, 0.6]
    var = [{"box": box, "src": "courtyard", "pads": crossed, "th": []}] + \
          [{"box": box, "src": "courtyard", "pads": straight, "th": []} for _ in range(3)]
    small = {"uuid": "s", "ref": "R1", "side": 0, "free": True, "x": 0.0, "y": 0.0, "rot0": 0.0, "var": var}
    return {"area": [[[0, 0], [60, 0], [60, 40], [0, 40]]], "keepouts": [], "parts": [fixed, small], "clr": 0.2}


def test_turn_rule_picks_uncrossed_variant():
    share = {"s": {"x": 3}, "x": {"s": 3}}
    pr = placer.Problem(_dump(), 1.0, share=share, share_w=2.0)
    pl = placer.Placer(pr, 0.25, time.time() + 60)
    pl.construct(0)
    r, i, j = pl.pos[0]
    pl._add(0, pl.pos[0], -1)
    pl.pos[0] = (0, i, j)  # start turned so the lines cross
    pl._add(0, pl.pos[0], 1)

    def cross():
        return pl.crossings(pl._lines(pl._abs_pads(0, pl.pos[0]), pl._abs_pads(None, None, pr.fixed[0])))
    assert cross() >= 1
    assert pl.turn_pass() == 1
    assert cross() == 0 and pl.pos[0][0] != 0


def test_turn_rule_off_without_flag():
    pr = placer.Problem(_dump(), 1.0)
    pl = placer.Placer(pr, 0.25, time.time() + 60)
    pl.construct(0)
    assert pl.turn_pass() == 0
